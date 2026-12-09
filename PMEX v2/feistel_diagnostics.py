
from feistel_sbox import generate_experimental_round_functions


def inspect_tables(round_count):
    tables = generate_experimental_round_functions(round_count)

    for index, table in enumerate(tables):
        print(f"\nRound {index + 1}")
        print("Table:", table)
        print("Unique outputs:", len(set(table)))
        print("Permutation:", len(set(table)) == 16)

        print("Output frequencies:")
        for value in range(16):
            count = table.count(value)
            if count:
                print(f"  {value:X}: {count}")


if __name__ == "__main__":
    inspect_tables(6)
