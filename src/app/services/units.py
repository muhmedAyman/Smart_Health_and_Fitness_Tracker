"""Strategy: the chosen unit system controls conversion, not the route."""
class MetricUnits:
    weight_label = "kg"

    def weight_from_input(self, value):
        return value

    def display_weight(self, value):
        return value


class ImperialUnits:
    weight_label = "lb"

    def weight_from_input(self, value):
        return value / 2.20462

    def display_weight(self, value):
        return round(value * 2.20462, 2)


def weight_strategy(preference):
    return ImperialUnits() if preference == "imperial" else MetricUnits()
