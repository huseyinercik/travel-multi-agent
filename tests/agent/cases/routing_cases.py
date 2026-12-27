
from dataclasses import dataclass


@dataclass(frozen=True)
class RoutingTestCase:
    test_id: str
    description: str
    user_input: str
    expected_agents: frozenset[str]


ROUTING_TEST_CASES = (
    RoutingTestCase(
        test_id="RT-001",
        description="Full Trip",
        user_input=(
            "Kapadokya için gezilecek yerleri, yerel restoranları "
            "ve yemekleri içeren 3 günlük gezi planı hazırla."
        ),
        expected_agents=frozenset({
            "travel_research",
            "restaurant_research",
            "itinerary_planning",
            "review_validation",
        }),
    ),
    RoutingTestCase(
        test_id="RT-002",
        description="Places Only",
        user_input="Kapadokya'da gezilecek turistik yerleri listele.",
        expected_agents=frozenset({
            "travel_research",
        }),
    ),
    RoutingTestCase(
        test_id="RT-003",
        description="Restaurant Only",
        user_input="Kapadokya'daki yerel restoranları ve yöresel yemekleri listele.",
        expected_agents=frozenset({
            "restaurant_research",
        }),
    ),
    RoutingTestCase(
        test_id="RT-004",
        description="Places + Itinerary",
        user_input=(
            "Kapadokya'daki turistik yerleri araştır ve "
            "bunlarla 2 günlük gezi programı hazırla."
        ),
        expected_agents=frozenset({
            "travel_research",
            "itinerary_planning",
            "review_validation",
        }),
    ),
)
