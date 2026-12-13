"""Read-only calculations from one native polling snapshot."""
from dataclasses import dataclass
import math


@dataclass(frozen=True)
class Calculation:
    key: str
    label: str
    numerator: str
    denominator: str
    factor: float = 1.0
    unit: str | None = None
    instantaneous: bool = False

    @property
    def sources(self):
        return (self.numerator, self.denominator)

    def calculate(self, data):
        a, b = (data.get(key) for key in self.sources)
        if any(type(v) not in (int, float) or not math.isfinite(v) for v in (a, b)):
            return None
        if a < 0 or b <= 0 or (self.instantaneous and a == 0):
            return None
        # Instantaneous heating COP is not meaningful during idle or cooling.
        if self.instantaneous and data.get('on_off_verdichter') != 'on':
            return None
        result = a / b * self.factor
        return round(result, 2) if math.isfinite(result) else None


CALCULATIONS = (
    Calculation('cop_instantaneous', 'Instantaneous heating COP', 'mp_089', 'mp_083', 1000, instantaneous=True),
    Calculation('cop_heating_cumulative', 'Cumulative heating COP', 'mp_052', 'mp_053'),
    Calculation('cop_dhw_cumulative', 'Cumulative DHW COP', 'mp_054', 'mp_055'),
    Calculation('cop_overall_cumulative', 'Overall cumulative COP', 'mp_084', 'mp_075'),
    Calculation('average_compressor_cycle', 'Estimated average compressor cycle duration', 'sp_173', 'mp_041', 60, 'min'),
    Calculation('average_dhw_cycle', 'Estimated average DHW cycle duration', 'sp_171', 'sp_375', 60, 'min'),
)

# Electrical consumption totals are observed increasing, with reset semantics provisional.
# Thermal totals are deliberately withheld from statistics until cooling/offset behaviour is known.
ELECTRICAL_TOTALS = frozenset({('MP', 53), ('MP', 55), ('MP', 75)})
