"""
IGRS - ConferenceControl 2.0
Servidor e cliente gNMI (gRPC Network Management Interface) baseado em yang/conference-control.yang.

Uso:
  Arrancar servidor:  python src/gnmi_server.py --port 57400
  Testar com cliente: python src/gnmi_server.py --client --port 57400 --path /conference-control/metrics
"""

import argparse
import json
import logging
import time
from concurrent import futures

import grpc

try:
    from pygnmi.spec import gnmi_pb2, gnmi_pb2_grpc
except ImportError:
    from pygnmi.spec.v080 import gnmi_pb2, gnmi_pb2_grpc

from metrics import MetricsManager

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [gNMI] %(levelname)s: %(message)s",
)
logger = logging.getLogger("gnmi_server")


def _path_to_elements(gnmi_path: gnmi_pb2.Path) -> list[str]:
    if not gnmi_path or not gnmi_path.elem:
        return []
    elements = []
    for elem in gnmi_path.elem:
        name = elem.name.strip()
        if ":" in name:
            name = name.split(":", 1)[1]
        if name:
            elements.append(name)
    return elements


def _str_to_gnmi_path(path_str: str) -> gnmi_pb2.Path:
    clean = (path_str or "").strip().strip("/")
    if not clean:
        return gnmi_pb2.Path(elem=[])
    elems = [gnmi_pb2.PathElem(name=part) for part in clean.split("/") if part]
    return gnmi_pb2.Path(elem=elems)


def _extract_by_path(tree: dict, elements: list[str]):
    current = tree
    for part in elements:
        if isinstance(current, dict) and part in current:
            current = current[part]
        else:
            return None
    return current


def _encode_typed_value(value, encoding: int) -> gnmi_pb2.TypedValue:
    if isinstance(value, bool):
        return gnmi_pb2.TypedValue(bool_val=value)
    if isinstance(value, int):
        return gnmi_pb2.TypedValue(uint_val=value)
    if isinstance(value, str):
        return gnmi_pb2.TypedValue(string_val=value)

    raw_json = json.dumps(value, ensure_ascii=False).encode("utf-8")
    if encoding == gnmi_pb2.Encoding.JSON:
        return gnmi_pb2.TypedValue(json_val=raw_json)
    return gnmi_pb2.TypedValue(json_ietf_val=raw_json)


class ConferenceControlGNMIServicer(gnmi_pb2_grpc.gNMIServicer):
    """Implementação do serviço gRPC gNMI para ConferenceControl 2.0."""

    def __init__(self, metrics_manager: MetricsManager):
        self.metrics_manager = metrics_manager

    def Capabilities(self, request, context):
        logger.info("Pedido Capabilities recebido")
        model = gnmi_pb2.ModelData(
            name="conference-control",
            organization="ISCTE-IUL - IGRS",
            version="2026-12-15",
        )
        return gnmi_pb2.CapabilityResponse(
            supported_models=[model],
            supported_encodings=[
                gnmi_pb2.Encoding.JSON_IETF,
                gnmi_pb2.Encoding.JSON,
            ],
            gNMI_version="0.10.0",
        )

    def Get(self, request, context):
        snapshot = self.metrics_manager.get_snapshot()
        encoding = request.encoding or gnmi_pb2.Encoding.JSON_IETF
        now_ns = time.time_ns()

        prefix_elems = _path_to_elements(request.prefix)
        paths = list(request.path) if request.path else [gnmi_pb2.Path(elem=[])]
        notifications = []

        for req_path in paths:
            elements = prefix_elems + _path_to_elements(req_path)
            logger.info("Pedido Get para caminho: /%s", "/".join(elements))

            if elements and elements[0] != "conference-control":
                target = _extract_by_path(snapshot.get("conference-control", {}), elements)
            else:
                target = _extract_by_path(snapshot, elements)

            if target is None:
                context.set_code(grpc.StatusCode.NOT_FOUND)
                context.set_details(f"Caminho YANG não encontrado: /{'/'.join(elements)}")
                return gnmi_pb2.GetResponse()

            update = gnmi_pb2.Update(
                path=req_path,
                val=_encode_typed_value(target, encoding),
            )
            notifications.append(
                gnmi_pb2.Notification(
                    timestamp=now_ns,
                    prefix=request.prefix,
                    update=[update],
                )
            )

        return gnmi_pb2.GetResponse(notification=notifications)

    def Subscribe(self, request_iterator, context):
        active_paths = [gnmi_pb2.Path(elem=[])]
        active_encoding = gnmi_pb2.Encoding.JSON_IETF

        for sub_req in request_iterator:
            if sub_req.HasField("poll"):
                yield from self._emit_snapshot_updates(
                    active_paths,
                    active_encoding,
                    send_sync=True,
                )
                continue

            if not sub_req.HasField("subscribe"):
                continue

            sub_list = sub_req.subscribe
            encoding = sub_list.encoding or gnmi_pb2.Encoding.JSON_IETF
            paths = [sub.path for sub in sub_list.subscription] or [gnmi_pb2.Path(elem=[])]
            active_paths = paths
            active_encoding = encoding
            mode = sub_list.mode

            if mode == gnmi_pb2.SubscriptionList.Mode.ONCE:
                logger.info("Subscribe ONCE recebido")
                yield from self._emit_snapshot_updates(paths, encoding, send_sync=True)
                return

            if mode == gnmi_pb2.SubscriptionList.Mode.POLL:
                logger.info("Subscribe POLL recebido")
                yield from self._emit_snapshot_updates(paths, encoding, send_sync=True)
                continue

            logger.info("Subscribe STREAM iniciado")
            interval_s = 2.0
            if sub_list.subscription and sub_list.subscription[0].sample_interval > 0:
                interval_s = max(0.5, sub_list.subscription[0].sample_interval / 1_000_000_000.0)

            yield from self._emit_snapshot_updates(paths, encoding, send_sync=True)
            while context.is_active():
                time.sleep(interval_s)
                yield from self._emit_snapshot_updates(paths, encoding, send_sync=False)

    def _emit_snapshot_updates(self, paths, encoding, send_sync: bool):
        snapshot = self.metrics_manager.get_snapshot()
        now_ns = time.time_ns()
        updates = []

        for req_path in paths:
            elements = _path_to_elements(req_path)
            if elements and elements[0] != "conference-control":
                target = _extract_by_path(snapshot.get("conference-control", {}), elements)
            else:
                target = _extract_by_path(snapshot, elements)

            if target is not None:
                updates.append(
                    gnmi_pb2.Update(
                        path=req_path,
                        val=_encode_typed_value(target, encoding),
                    )
                )

        if updates:
            yield gnmi_pb2.SubscribeResponse(
                update=gnmi_pb2.Notification(timestamp=now_ns, update=updates)
            )
        if send_sync:
            yield gnmi_pb2.SubscribeResponse(sync_response=True)

    def Set(self, request, context):
        context.set_code(grpc.StatusCode.UNIMPLEMENTED)
        context.set_details("Os KPIs do ConferenceControl 2.0 são read-only (config false).")
        return gnmi_pb2.SetResponse()


def serve(host: str = "0.0.0.0", port: int = 57400) -> None:
    metrics_manager = MetricsManager()
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=8))
    gnmi_pb2_grpc.add_gNMIServicer_to_server(
        ConferenceControlGNMIServicer(metrics_manager),
        server,
    )
    bind_addr = f"{host}:{port}"
    server.add_insecure_port(bind_addr)
    server.start()
    logger.info("Servidor gNMI ConferenceControl 2.0 ativo em %s", bind_addr)
    try:
        server.wait_for_termination()
    except KeyboardInterrupt:
        logger.info("A encerrar servidor gNMI...")
        server.stop(0)


def run_client(host: str = "127.0.0.1", port: int = 57400, path: str = "/conference-control/metrics") -> None:
    channel = grpc.insecure_channel(f"{host}:{port}")
    stub = gnmi_pb2_grpc.gNMIStub(channel)

    cap = stub.Capabilities(gnmi_pb2.CapabilityRequest())
    print("=== gNMI Capabilities ===")
    for m in cap.supported_models:
        print(f"Model: {m.name} | Org: {m.organization} | Version: {m.version}")

    print(f"\n=== gNMI Get ({path}) ===")
    resp = stub.Get(
        gnmi_pb2.GetRequest(
            path=[_str_to_gnmi_path(path)],
            encoding=gnmi_pb2.Encoding.JSON_IETF,
        )
    )
    for notif in resp.notification:
        for upd in notif.update:
            raw = upd.val.json_ietf_val or upd.val.json_val
            if raw:
                print(json.dumps(json.loads(raw.decode("utf-8")), indent=2, ensure_ascii=False))
            else:
                print(upd.val)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Servidor e Cliente gNMI - ConferenceControl 2.0")
    parser.add_argument("--host", default="0.0.0.0", help="Endereço de escuta/destino")
    parser.add_argument("--port", type=int, default=57400, help="Porto gRPC/gNMI (default: 57400)")
    parser.add_argument("--client", action="store_true", help="Executa em modo cliente de teste")
    parser.add_argument(
        "--path",
        default="/conference-control/metrics",
        help="Caminho YANG a consultar no modo cliente",
    )
    args = parser.parse_args()

    if args.client:
        target_host = "127.0.0.1" if args.host == "0.0.0.0" else args.host
        run_client(host=target_host, port=args.port, path=args.path)
    else:
        serve(host=args.host, port=args.port)
