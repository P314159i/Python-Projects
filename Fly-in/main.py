import sys
from pathlib import Path
from src.droning_around import drone_trafficing

if __name__ == "__main__":

    folders = [p.name for p in Path("maps").rglob("*") if p.is_dir()]
    flag = True
    print(f"\n{'*' * 45}\n")

    while flag:
        difficulty = input(f"\nHit me! How difficult? {folders}: ")
        for f in folders:
            if difficulty == f:
                print(f"\nᯓ★ {difficulty.upper()}!\n")
                flag = False
                break
        else:
            print("\n\n\n...try again, you dyslexic.\n")

    path = None
    maps = [m for m in (Path("maps") / difficulty).glob("*.txt")]
    while path is None:
        map = input(f"Choose a map: {[m.stem[3:] for m in maps]}: ")
        path = next((m for m in maps if map == m.stem[3:]), None)
        if path is not None:
            try:
                drone_trafficing(path)
            except (RuntimeError, AssertionError) as e:
                sys.exit(str(e))
            except FileNotFoundError:
                raise SystemExit(f"Map file not found: {path}")
            except PermissionError:
                raise SystemExit(f"Permission denied: {path}")
            except UnicodeDecodeError:
                raise SystemExit("Invalid file encoding")
            except OSError as e:
                raise SystemExit(f"File error: {e}")
            except ValueError as e:
                raise SystemExit(f"Invalid map: {e}")
            break
        print("\n...try again, you dyslexic.\n")

    print("\n...done!\n")
