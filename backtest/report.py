from .engine import BacktestResult


def print_report(result: BacktestResult) -> str:
    lines = [
        "",
        "=" * 50,
        "  BACKTEST REPORT",
        "=" * 50,
        f"  Initial Capital:  {result.initial_capital:>15,.0f} KRW",
        f"  Final Capital:    {result.final_capital:>15,.0f} KRW",
        f"  Total Return:     {result.total_return_pct:>14.2f}%",
        f"  Max Drawdown:     {result.max_drawdown_pct:>14.2f}%",
        "-" * 50,
        f"  Total Trades:     {result.total_trades:>15d}",
        f"  Winning Trades:   {result.winning_trades:>15d}",
        f"  Losing Trades:    {result.losing_trades:>15d}",
    ]

    if result.winning_trades + result.losing_trades > 0:
        win_rate = (
            result.winning_trades
            / (result.winning_trades + result.losing_trades)
            * 100
        )
        lines.append(f"  Win Rate:         {win_rate:>14.1f}%")

    lines.append("=" * 50)

    if result.trades:
        lines.append("")
        lines.append("  Recent Trades:")
        for t in result.trades[-10:]:
            side = t["side"].upper()
            lines.append(
                f"    {t['datetime']}  {side:4s}  "
                f"{t['price']:>12,.0f}  vol={t['volume']:.8f}"
            )

    lines.append("")
    report = "\n".join(lines)
    print(report)
    return report
