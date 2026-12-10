
import pandas as pd


def test_candidate_expansion():
    # Simulasi kandidat utama.
    candidates = pd.DataFrame({
        "material_id": ["M001", "M002", "M003", "M004", "M005"],
        "difficulty": [
            "Mudah", "Mudah", "Sedang", "Sedang", "Sulit"
        ]
    })

    top_k = 5

    allowed_difficulty = ["Mudah", "Sedang"]
    expanded_difficulty = ["Sulit"]

    # Tahap pertama: kandidat utama.
    primary = candidates[
        candidates["difficulty"].isin(allowed_difficulty)
    ].copy()

    primary["expanded"] = False

    print("KANDIDAT UTAMA")
    print(primary.to_string(index=False))

    # Tahap kedua: perluasan kandidat.
    if len(primary) < top_k and expanded_difficulty:
        additional = candidates[
            candidates["difficulty"].isin(expanded_difficulty)
        ].copy()

        additional = additional[
            ~additional["material_id"].isin(primary["material_id"])
        ].copy()

        additional["expanded"] = True

        primary = pd.concat(
            [primary, additional],
            ignore_index=True
        )

    print("\nHASIL CANDIDATE EXPANSION")
    print(primary.to_string(index=False))

    # Validasi.
    assert len(primary) == 5
    assert primary["expanded"].sum() == 1
    assert "Sulit" in primary.loc[
        primary["expanded"], "difficulty"
    ].values

    print("\nTEST BERHASIL!")
    print("Candidate expansion berjalan dengan benar.")


if __name__ == "__main__":
    test_candidate_expansion()
