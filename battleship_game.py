#!/usr/bin/env python3
"""Battleship — sink the hidden fleet on an 8x8 grid (terminal edition).

Features: randomly placed fleet (lengths 4, 3, 3, 2, 2), coordinate
guessing (e.g. B3), hit/miss/sunk tracking, 30-shot limit, replayable.
Run:  python3 battleship_game.py
"""
import argparse
import random
import sys

SIZE = 8
SHIPS = [("Carrier", 4), ("Battleship", 3), ("Cruiser", 3), ("Destroyer", 2), ("Submarine", 2)]
MAX_SHOTS = 30


def place_ships():
    ships = []
    occupied = set()
    for name, length in SHIPS:
        while True:
            horizontal = random.choice([True, False])
            r = random.randint(0, SIZE - 1)
            c = random.randint(0, SIZE - 1)
            cells = [(r, c + i) if horizontal else (r + i, c) for i in range(length)]
            if all(0 <= rr < SIZE and 0 <= cc < SIZE and (rr, cc) not in occupied for rr, cc in cells):
                ships.append({"name": name, "cells": set(cells), "hits": set()})
                occupied.update(cells)
                break
    return ships


def render(shots, hits):
    print("   " + " ".join(str(i + 1) for i in range(SIZE)))
    for r in range(SIZE):
        row = []
        for c in range(SIZE):
            if (r, c) in hits:
                row.append("X")
            elif (r, c) in shots:
                row.append("o")
            else:
                row.append("~")
        print(f"{chr(ord('A') + r)}  " + " ".join(row))
    print("X = hit, o = miss, ~ = unknown")


def parse(coord):
    coord = coord.strip().upper()
    if len(coord) < 2 or not coord[0].isalpha():
        return None
    r = ord(coord[0]) - ord("A")
    try:
        c = int(coord[1:]) - 1
    except ValueError:
        return None
    if 0 <= r < SIZE and 0 <= c < SIZE:
        return (r, c)
    return None


def main():
    parser = argparse.ArgumentParser(description="Battleship — sink all 5 ships in 30 shots.")
    parser.add_argument("--seed", type=int, default=None, help="Random seed for a fixed fleet layout")
    args = parser.parse_args()
    if args.seed is not None:
        random.seed(args.seed)
    ships = place_ships()
    shots, hits = set(), set()
    print("=== BATTLESHIP ===")
    print(f"Sink all {len(ships)} ships in {MAX_SHOTS} shots. Enter a coordinate like B3 (q to quit).")
    while len(shots) < MAX_SHOTS:
        render(shots, hits)
        print(f"Shots used: {len(shots)}/{MAX_SHOTS}  |  Ships sunk: {sum(1 for s in ships if s['hits'] == s['cells'])}/{len(ships)}")
        try:
            raw = input("Fire at: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGame aborted.")
            return
        if raw.lower() in ("q", "quit"):
            print("You retreated. The fleet survives...")
            return
        target = parse(raw)
        if target is None:
            print("Invalid coordinate — use a letter A-H and number 1-8, e.g. D5.")
            continue
        if target in shots:
            print("You already fired there!")
            continue
        shots.add(target)
        struck = None
        for ship in ships:
            if target in ship["cells"]:
                ship["hits"].add(target)
                hits.add(target)
                struck = ship
                break
        if struck:
            if struck["hits"] == struck["cells"]:
                print(f"💥 HIT — you SUNK the {struck['name']}!")
            else:
                print("💥 HIT!")
        else:
            print("💦 Miss.")
        if all(s["hits"] == s["cells"] for s in ships):
            render(shots, hits)
            print(f"\n🏆 VICTORY! You sank the whole fleet in {len(shots)} shots!")
            return
    render(shots, hits)
    remaining = [s["name"] for s in ships if s["hits"] != s["cells"]]
    print(f"\nOut of shots! The surviving ships were: {', '.join(remaining)}")


if __name__ == "__main__":
    main()
