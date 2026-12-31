"""Dry-run regression tests; no real instruments or network ports."""
import unittest
from pylabrobot.liquid_handling import LiquidHandler
from pylabrobot.liquid_handling.backends import LiquidHandlerChatterboxBackend
from pylabrobot.resources.hamilton import STARLetDeck
from simulator import make_demo, run_demo


class TestVirtualRobot(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.robot = LiquidHandler(backend=LiquidHandlerChatterboxBackend(), deck=STARLetDeck())
        self.resources = make_demo(self.robot.deck)
        await self.robot.setup()

    async def asyncTearDown(self):
        await self.robot.stop()

    async def test_virtual_transfer_state(self):
        _, source, destination = self.resources
        self.assertEqual(source.tracker.get_used_volume(), 100)
        self.assertEqual(destination.tracker.get_used_volume(), 0)
        await run_demo(self.robot, self.resources)
        self.assertEqual(source.tracker.get_used_volume(), 80)
        self.assertEqual(destination.tracker.get_used_volume(), 20)
        self.assertEqual(source.tracker.get_used_volume() + destination.tracker.get_used_volume(), 100)
