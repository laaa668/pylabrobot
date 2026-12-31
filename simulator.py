"""Dry-run only: initialize a virtual PyLabRobot liquid handler."""
import argparse
import asyncio
import socket
from pylabrobot.liquid_handling import LiquidHandler
from pylabrobot.liquid_handling.backends import LiquidHandlerChatterboxBackend
from pylabrobot.resources import Coordinate, set_tip_tracking, set_volume_tracking
from pylabrobot.resources.hamilton import STARLetDeck, hamilton_96_tiprack_300uL
from pylabrobot.resources.corning import cor_96_wellplate_360uL_Fb
from pylabrobot.visualizer.visualizer import Visualizer


def check_ports(http_port, ws_port, host):
    if http_port == ws_port:
        raise ValueError("HTTP and WebSocket ports must differ.")
    for port in (http_port, ws_port):
        with socket.socket() as sock:
            try:
                sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                sock.bind((host, port))
            except OSError as exc:
                raise RuntimeError(f'Cannot bind {host}:{port}: {exc}') from exc


def make_demo(deck):
    set_tip_tracking(True)
    set_volume_tracking(True)
    tips = hamilton_96_tiprack_300uL('demo_tips')
    plate = cor_96_wellplate_360uL_Fb('demo_plate')
    deck.assign_child_resource(tips, location=Coordinate(100, 100, 100))
    deck.assign_child_resource(plate, location=Coordinate(300, 100, 100))
    source, destination = plate['A1'][0], plate['A2'][0]
    source.tracker.set_volume(100)
    return tips, source, destination


async def run_demo(robot, resources):
    tips, source, destination = resources
    await robot.pick_up_tips(tips['A1'])
    await robot.aspirate([source], vols=[20])
    await robot.dispense([destination], vols=[20])
    await robot.return_tips()
    result = (source.tracker.get_used_volume(), destination.tracker.get_used_volume())
    assert result == (80, 20), f'Unexpected simulated state: {result}'
    print(f'Demo passed: A1={result[0]} uL, A2={result[1]} uL.')


async def main(visualize: bool, demo: bool, http_port: int, ws_port: int, host: str):
    if visualize:
        check_ports(http_port, ws_port, host)
    robot = LiquidHandler(backend=LiquidHandlerChatterboxBackend(), deck=STARLetDeck())
    resources = make_demo(robot.deck) if demo else None
    await robot.setup()
    print('Virtual robot initialized (no physical hardware).')
    vis = None
    try:
        if visualize:
            vis = Visualizer(resource=robot, host=host, open_browser=False, fs_port=http_port, ws_port=ws_port)
            await vis.setup()
            print(f'Open http://127.0.0.1:{vis.fs_port} in your browser. Press Ctrl+C to stop.')
            if resources is not None:
                await run_demo(robot, resources)
            await asyncio.Event().wait()
        else:
            if resources is not None:
                await run_demo(robot, resources)
            print('Headless smoke test passed.')
    finally:
        if vis is not None and vis.setup_finished:
            await vis.stop()
        await robot.stop()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--visualizer', action='store_true')
    parser.add_argument('--demo', action='store_true', help='Run a synthetic volume-tracking test, no hardware.')
    parser.add_argument('--http-port', type=int, default=1337)
    parser.add_argument('--ws-port', type=int, default=2121)
    parser.add_argument('--host', choices=('127.0.0.1', '0.0.0.0'), default='127.0.0.1', help='Bind address; use 0.0.0.0 only inside a container with local port publishing.')
    args = parser.parse_args()
    if not all(1 <= port <= 65535 for port in (args.http_port, args.ws_port)):
        parser.error('Ports must be between 1 and 65535.')
    try:
        asyncio.run(main(args.visualizer, args.demo, args.http_port, args.ws_port, args.host))
    except KeyboardInterrupt:
        pass
