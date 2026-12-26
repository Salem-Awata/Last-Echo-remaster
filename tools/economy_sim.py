"""Wave 1-30 steel economy simulation. Run with python -m tools.economy_sim."""
import argparse
import statistics

from last_echo.constants import COIN_VALUE, steel_reroll_price, steel_shop_price
from last_echo.rewards import Rewards
from last_echo_game import Game


def wave_sources(game, wave, toll=False, breakable_collection=1.0):
    breakable_collection = min(1.0, max(0.0, breakable_collection))
    rewards = Rewards()
    rewards.configure_wave(wave, steel=True)
    treasure = sum(room.room_type == "treasure" for room in game.rooms)
    breaks = sum(
        1 for row in game.grid.flags for flag in row
        if flag is not None and flag.kind.startswith("destructible"))
    before = len(rewards.drops)
    for _ in range(treasure):
        rewards.world_drop(0, 0)
    treasure_coins = (len(rewards.drops) - before) * COIN_VALUE
    before = len(rewards.drops)
    for _ in range(breaks):
        rewards.world_drop(0, 0)
    break_coins = ((len(rewards.drops) - before) * COIN_VALUE
                   * breakable_collection)

    kill_coins = courier_coins = boss_coins = toll_coins = 0
    for enemy in game.enemies:
        before_drops = len(rewards.drops)
        rewards.kill_drop(enemy.x, enemy.y)
        kill_coins += (len(rewards.drops) - before_drops) * COIN_VALUE
        if enemy.kind == "courier":
            before_coins = rewards.coins
            rewards.bonus_coins(10)
            courier_coins += rewards.coins - before_coins
        if enemy.kind == "architect":
            before_coins = rewards.coins
            rewards.bonus_coins(30)
            boss_coins += rewards.coins - before_coins
        if toll:
            before_coins = rewards.coins
            rewards.bonus_coins(2)
            toll_coins += rewards.coins - before_coins
    total = (kill_coins + courier_coins + boss_coins + toll_coins
             + break_coins + treasure_coins)
    return {
        "kill": kill_coins,
        "courier": courier_coins,
        "boss": boss_coins,
        "toll": toll_coins,
        "breakable": break_coins,
        "treasure": treasure_coins,
        "total": total,
    }


def simulate_purchases(incomes):
    coins = purchases = 0
    rows = []
    previous_buy = 0
    gaps = []
    for wave, income in enumerate(incomes, 1):
        coins += income
        price = steel_shop_price(0, wave, purchases)
        bought = coins >= price
        if bought:
            coins -= price
            purchases += 1
            gaps.append(wave - previous_buy)
            previous_buy = wave
        rows.append({
            "wave": wave,
            "income": income,
            "price": price,
            "bought": bought,
            "left": coins,
            "reroll": steel_reroll_price(wave, 0),
        })
    trailing = len(incomes) - previous_buy
    return rows, {
        "purchases": purchases,
        "average_gap": statistics.mean(gaps) if gaps else 0,
        "max_gap": max(gaps) if gaps else len(incomes),
        "trailing_gap": trailing if previous_buy else len(incomes),
    }


def simulate(seeds=range(1, 11), waves=30, breakable_collection=1.0):
    rows = []
    for wave in range(1, waves + 1):
        games = [(seed, Game(seed, wave=wave)) for seed in seeds]
        base = [wave_sources(game, wave, breakable_collection=breakable_collection)
                for _, game in games]
        with_toll = [wave_sources(game, wave, toll=True,
                                  breakable_collection=breakable_collection)
                     for _, game in games]
        row = {"wave": wave, "enemies": statistics.mean(len(game.enemies) for _, game in games)}
        for key in ("kill", "courier", "boss", "breakable", "treasure", "total"):
            row[key] = statistics.mean(item[key] for item in base)
        row["base"] = row["total"]
        row["with_toll"] = statistics.mean(item["total"] for item in with_toll)
        row["toll"] = row["with_toll"] - row["base"]
        rows.append(row)
    incomes = [int(round(row["base"])) for row in rows]
    purchase_rows, summary = simulate_purchases(incomes)
    for row, purchase in zip(rows, purchase_rows):
        row.update({key: value for key, value in purchase.items() if key != "wave"})
    return rows, summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seeds", type=int, default=10)
    parser.add_argument("--waves", type=int, default=30)
    parser.add_argument("--breakable-collection", type=float, default=1.0)
    args = parser.parse_args()
    rows, summary = simulate(range(1, args.seeds + 1), args.waves,
                             args.breakable_collection)
    print("wave enemies kills courier boss breakable treasure base toll_bonus with_toll "
          "upgrade reroll base_buy base_left")
    for row in rows:
        print(
            f"{row['wave']:>2} {row['enemies']:>7.1f} {row['kill']:>5.1f} "
            f"{row['courier']:>7.1f} {row['boss']:>4.1f} {row['breakable']:>9.1f} "
            f"{row['treasure']:>8.1f} {row['base']:>5.1f} {row['toll']:>10.1f} "
            f"{row['with_toll']:>9.1f} {row['price']:>7} {row['reroll']:>6} "
            f"{'yes' if row['bought'] else 'no ':>8} {row['left']:>9}")
    print(
        f"seeds={args.seeds} waves={args.waves} "
        f"breakable_collection={args.breakable_collection:.2f} "
        f"purchases={summary['purchases']} average_gap={summary['average_gap']:.2f} "
        f"max_gap={summary['max_gap']} trailing_gap={summary['trailing_gap']} "
        f"peak_left={max(row['left'] for row in rows)}")
    print("base_buy/base_left simulate rounded average base income (Toll excluded); "
          "toll_bonus is optional income.")


if __name__ == "__main__":
    main()
