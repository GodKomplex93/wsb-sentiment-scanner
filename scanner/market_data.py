from dataclasses import dataclass
from typing import Protocol


@dataclass
class MarketSnapshot:
    ticker: str
    price: float
    change_percent: float
    volume: int
    average_volume: int

    @property
    def relative_volume(self) -> float:
        if self.average_volume == 0:
            return 0.0

        return self.volume / self.average_volume


@dataclass
class OptionContract:
    ticker: str
    expiration: str
    strike: float
    contract_type: str
    bid: float
    ask: float
    last_price: float
    volume: int
    open_interest: int
    implied_volatility: float
    delta: float | None = None

    @property
    def volume_to_open_interest(self) -> float:
        if self.open_interest == 0:
            return float(self.volume)

        return self.volume / self.open_interest


class MarketDataProvider(Protocol):
    """Common interface for Tradier, Alpaca, Polygon, or another provider."""

    def get_market_snapshot(self, ticker: str) -> MarketSnapshot:
        ...

    def get_option_chain(
        self,
        ticker: str,
        expiration: str | None = None,
    ) -> list[OptionContract]:
        ...


if __name__ == "__main__":
    sample_stock = MarketSnapshot(
        ticker="NVDA",
        price=180.50,
        change_percent=2.4,
        volume=75_000_000,
        average_volume=50_000_000,
    )

    sample_option = OptionContract(
        ticker="NVDA",
        expiration="2026-08-21",
        strike=185.00,
        contract_type="call",
        bid=4.20,
        ask=4.35,
        last_price=4.28,
        volume=12_441,
        open_interest=3_100,
        implied_volatility=0.42,
        delta=0.61,
    )

    print(sample_stock)
    print(f"Relative Volume: {sample_stock.relative_volume:.2f}x")

    print(sample_option)
    print(
        "Option Volume/Open Interest: "
        f"{sample_option.volume_to_open_interest:.2f}x"
    )