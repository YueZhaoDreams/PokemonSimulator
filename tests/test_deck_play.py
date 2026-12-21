from app.config import ADMIN_EMAIL, ADMIN_PASSWORD
from app.engine.deck_play import (
    default_strategy_id_for,
    strategies_for_deck,
    shipped_strategy_names_for,
)
from app.main import app
from fastapi.testclient import TestClient


SEED_A = {
    "id": "seed-a",
    "cards": [{"name": "Dondozo"}, {"name": "Starly"}, {"name": "Staravia"}, {"name": "Staraptor"}, {"name": "Orthworm"}],
}
SEED_B = {
    "id": "seed-b",
    "cards": [{"name": "Spheal"}, {"name": "Sealeo"}, {"name": "Walrein"}, {"name": "Pikachu"}, {"name": "Electrike"}],
}


def _client(tmp_path, monkeypatch):
    monkeypatch.setattr("app.db.DB_PATH", tmp_path / "app.db")

    async def _noop():
        return None

    monkeypatch.setattr("app.main.start_cursor_runtime", _noop)
    monkeypatch.setattr("app.main.stop_cursor_runtime", _noop)
    return TestClient(app)


def test_seed_decks_carry_their_own_strategies():
    assert shipped_strategy_names_for(SEED_A) == ["thrifty"]
    assert default_strategy_id_for(SEED_A) == "thrifty"
    assert shipped_strategy_names_for(SEED_B) == ["shock", "nuzzle", "control"]
    assert default_strategy_id_for({"id": "seed-c60"}) == "party"
    assert shipped_strategy_names_for({"id": "seed-c60"}) == ["party"]
    assert shipped_strategy_names_for({"id": "seed-f"}) == ["carnival"]
    assert default_strategy_id_for({"id": "seed-g"}) == "g"
    assert default_strategy_id_for({"id": "seed-kecleon"}) == "kecleon"


def test_strategy_view_shows_combos_and_preferences_from_the_list():
    plays = strategies_for_deck(SEED_A)
    assert plays[0]["id"] == "thrifty"
    assert plays[0]["default"] is True
    combo_ids = {row["id"] for row in plays[0]["combos"]}
    assert "cmb_dondozo_hydro" in combo_ids
    assert "cmb_staraptor_line" in combo_ids
    prefs = {row["id"]: row["value"] for row in plays[0]["preferences"]}
    assert "prefer_damage" in prefs
    assert prefs["prefer_damage"] > 0
    hydro = next(row for row in plays[0]["combos"] if row["id"] == "cmb_dondozo_hydro")
    assert hydro["cards"] == ["Dondozo"]


def test_shock_combos_drop_cards_missing_from_the_list():
    plays = strategies_for_deck({"id": "seed-b", "cards": [{"name": "Pikachu"}]})
    shock = next(row for row in plays if row["id"] == "shock")
    titles = {row["title"] for row in shock["combos"]}
    assert "Walrein line" not in titles
    assert "Pikachu chip" in titles
    chip = next(row for row in shock["combos"] if row["title"] == "Pikachu chip")
    assert chip["cards"] == ["Pikachu"]
    assert chip["missing"] == ["Electrike"]


def test_nuzzle_hydro_insurance_is_complete_with_two_bench_bodies():
    plays = strategies_for_deck(
        {"id": "seed-e", "cards": [{"name": "Pikachu"}, {"name": "Wailmer"}, {"name": "Sudowoodo"}]}
    )
    nuzzle = next(row for row in plays if row["id"] == "nuzzle")
    hydro = next(row for row in nuzzle["combos"] if row["id"] == "cmb_hydro_insurance")
    assert hydro["cards"] == ["Wailmer", "Sudowoodo"]
    assert "missing" not in hydro


def test_mega_wall_still_lists_mega_when_only_clefable_is_present():
    plays = strategies_for_deck({"id": "seed-c60", "cards": [{"name": "Clefairy"}, {"name": "Clefable"}]})
    party = next(row for row in plays if row["id"] == "party")
    wall = next(row for row in party["combos"] if row["id"] == "cmb_mega_wall")
    assert wall["cards"] == ["Clefable"]
    assert "Mega Clefable ex" in wall["missing"]
    assert "Clefable ex" not in wall.get("missing", [])


def test_party_combo_does_not_mark_the_other_mewtwo_printing_missing():
    plays = strategies_for_deck(
        {"id": "seed-c60", "cards": [{"name": "Clefairy"}, {"name": "Mewtwo ex"}, {"name": "Clefable ex"}]}
    )
    party = next(row for row in plays if row["id"] == "party")
    charge = next(row for row in party["combos"] if row["id"] == "cmb_mewtwo_charge")
    assert charge["cards"] == ["Mewtwo ex"]
    assert "missing" not in charge


def test_partial_combo_lists_the_missing_partner():
    plays = strategies_for_deck({"id": "seed-g", "cards": [{"name": "Ledyba"}, {"name": "Clefairy"}]})
    plan = next(row for row in plays if row["id"] == "g")
    ledian = next(row for row in plan["combos"] if row["id"] == "cmb_ledian_pattern")
    assert ledian["cards"] == ["Ledyba"]
    assert ledian["missing"] == ["Ledian"]


def test_custom_deck_matches_library_hooks_or_balanced():
    cubone = {"id": "deck-cubone", "cards": [{"name": "Cubone"}]}
    assert shipped_strategy_names_for(cubone) == ["balanced"]
    partyish = {"id": "deck-party", "cards": [{"name": "Clefairy"}, {"name": "Mewtwo ex"}]}
    assert "party" in shipped_strategy_names_for(partyish)
    copied_b = {
        "id": "deck-copy-b",
        "cards": [{"name": name} for name in ("Pikachu", "Electrike", "Spheal", "Sealeo", "Walrein", "Plusle", "Roselia")],
    }
    assert shipped_strategy_names_for(copied_b)[0] == "shock"
    copied_g = {
        "id": "deck-copy-g",
        "cards": [{"name": name} for name in ("Clefairy", "Ledyba", "Ledian", "Starly", "Staravia", "Staraptor", "Munkidori")],
    }
    assert shipped_strategy_names_for(copied_g)[0] == "g"
    assert shipped_strategy_names_for({"id": "seed-e"})[0] == "shock"


def test_api_decks_include_strategies_and_simulate_uses_deck_defaults(tmp_path, monkeypatch):
    with _client(tmp_path, monkeypatch) as client:
        login = client.post("/api/auth/login", json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD})
        assert login.status_code == 200
        decks = {row["id"]: row for row in client.get("/api/decks").json()}
        seed_a = decks["seed-a"]
        seed_b = decks["seed-b"]
        assert seed_a["default_strategy_id"] == "thrifty"
        assert [row["id"] for row in seed_a["strategies"]] == ["thrifty"]
        assert [row["id"] for row in seed_b["strategies"][:3]] == ["shock", "nuzzle", "control"]
        assert seed_b["strategies"][0]["combos"]
        assert seed_b["strategies"][0]["preferences"]
        copied_c60 = client.post(
            "/api/decks",
            json={"name": "Copied C60", "cards": decks["seed-c60"]["cards"]},
        ).json()
        copied_h = client.post(
            "/api/decks",
            json={"name": "Copied H", "cards": decks["seed-h"]["cards"]},
        ).json()
        copied_doll = client.post(
            "/api/decks",
            json={"name": "Copied Doll", "cards": decks["seed-doll"]["cards"]},
        ).json()
        assert copied_c60["default_strategy_id"] == "party"
        assert copied_h["default_strategy_id"] == "nuzzle"
        assert copied_doll["default_strategy_id"] == "doll"
        cut_h = list(decks["seed-h"]["cards"])
        cut_h.pop()
        cut = client.post("/api/decks", json={"name": "Cut H", "cards": cut_h}).json()
        assert cut["default_strategy_id"] == "nuzzle"
        edited_h = list(decks["seed-h"]["cards"])[:-20] + [{"name": "Cubone"}] * 20
        edited_h_deck = client.post("/api/decks", json={"name": "Edited H", "cards": edited_h}).json()
        assert edited_h_deck["default_strategy_id"] == "nuzzle"
        edited_doll = list(decks["seed-doll"]["cards"])[:-20] + [{"name": "Cubone"}] * 20
        edited_doll_deck = client.post("/api/decks", json={"name": "Edited Doll", "cards": edited_doll}).json()
        assert edited_doll_deck["default_strategy_id"] == "doll"
        fetched = client.get("/api/decks/seed-b").json()
        assert fetched["default_strategy_id"] == "shock"
        doll = client.get("/api/decks/seed-doll").json()
        doll_cards = {card for combo in doll["strategies"][0]["combos"] for card in combo["cards"]}
        assert "Robo Substitute Team Flare Gear" in doll_cards
        doll_wall = next(combo for combo in doll["strategies"][0]["combos"] if combo["id"] == "cmb_doll_wall")
        assert "Cleffa" not in doll_wall["preference"]
        locked_doll = client.post(
            "/api/strategies",
            json={
                "name": "doll lock",
                "deck_id": "seed-doll",
                "spec": {"name": "doll", "prefer_damage": 0.2},
            },
        )
        assert locked_doll.status_code == 200, locked_doll.text
        doll_after = client.get("/api/decks/seed-doll").json()
        saved = next(row for row in doll_after["strategies"] if row["id"] == locked_doll.json()["id"])
        saved_ids = {combo["id"] for combo in saved["combos"]}
        assert "cmb_doll_wall" in saved_ids
        legacy = client.post(
            "/api/strategies",
            json={"name": "admin overlay", "spec": {"name": "thrifty", "prefer_damage": 0.41}},
        )
        assert legacy.status_code == 200, legacy.text
        seed_a_after = client.get("/api/decks/seed-a").json()
        assert any(row["id"] == legacy.json()["id"] for row in seed_a_after["strategies"])
        sim = client.post(
            "/api/simulate",
            json={"deck_a_id": "seed-a", "deck_b_id": "seed-b", "games": 2, "seed": 1},
        )
        assert sim.status_code == 200, sim.text
        assert sim.json()["strategies"]["a"]["name"] == "thrifty"
        assert sim.json()["strategies"]["b"]["name"] == "shock"
        listed = client.get("/api/simulations").json()
        latest = next(row for row in listed if row["id"] == sim.json()["id"])
        assert latest["strategy_a"] == "thrifty"
        assert latest["strategy_b"] == "shock"
        assert latest["deck_a"]
        assert latest["deck_b"]
        other_plan = client.post(
            "/api/strategies",
            json={
                "name": "Set B only",
                "deck_id": "seed-b",
                "spec": {"name": "shock", "prefer_damage": 0.19},
            },
        )
        assert other_plan.status_code == 200, other_plan.text
        crossed = client.post(
            "/api/simulate",
            json={
                "deck_a_id": "seed-a",
                "deck_b_id": "seed-b",
                "games": 2,
                "seed": 1,
                "strategy_a": other_plan.json()["id"],
            },
        )
        assert crossed.status_code == 200, crossed.text
        assert crossed.json()["strategy_labels"]["a"] == "Set B only"
        client.delete(f"/api/strategies/{other_plan.json()['id']}")
        custom = client.post(
            "/api/simulate",
            json={
                "deck_a_id": "seed-a",
                "deck_b_id": "seed-b",
                "games": 2,
                "seed": 1,
                "strategy_a": {"name": "thrifty", "prefer_damage": 0.41},
            },
        )
        assert custom.status_code == 200, custom.text
        assert custom.json()["strategy_ids"]["a"] == ""
        assert "{" not in str(custom.json()["strategy_ids"]["a"])
        assert custom.json()["strategy_labels"]["a"] == "thrifty"
        named = client.post(
            "/api/strategies",
            json={
                "name": "Set A named overlay",
                "deck_id": "seed-a",
                "spec": {"name": "thrifty", "prefer_damage": 0.41},
            },
        )
        assert named.status_code == 200, named.text
        by_name = client.post(
            "/api/simulate",
            json={
                "deck_a_id": "seed-a",
                "deck_b_id": "seed-b",
                "games": 2,
                "seed": 1,
                "strategy_a": "Set A named overlay",
            },
        )
        assert by_name.status_code == 200, by_name.text
        assert by_name.json()["strategies"]["a"]["prefer_damage"] == 0.41
        assert by_name.json()["strategy_labels"]["a"] == "Set A named overlay"
        assert by_name.json()["strategy_ids"]["a"] == named.json()["id"]
        clash = client.post(
            "/api/strategies",
            json={
                "name": "nuzzle",
                "deck_id": "seed-a",
                "spec": {"name": "thrifty", "prefer_damage": 0.11},
            },
        )
        assert clash.status_code == 200, clash.text
        library_nuzzle = client.post(
            "/api/simulate",
            json={
                "deck_a_id": "seed-a",
                "deck_b_id": "seed-b",
                "games": 2,
                "seed": 1,
                "strategy_a": "nuzzle",
            },
        )
        assert library_nuzzle.status_code == 200, library_nuzzle.text
        assert library_nuzzle.json()["strategies"]["a"]["name"] == "nuzzle"
        assert library_nuzzle.json()["strategies"]["a"]["prefer_damage"] != 0.11
        assert library_nuzzle.json()["strategy_ids"]["a"] == "nuzzle"
        client.delete(f"/api/strategies/{clash.json()['id']}")
        unknown = client.post(
            "/api/simulate",
            json={
                "deck_a_id": "seed-a",
                "deck_b_id": "seed-b",
                "games": 2,
                "seed": 1,
                "strategy_a": "not-a-real-plan",
            },
        )
        assert unknown.status_code == 400
        client.delete(f"/api/strategies/{named.json()['id']}")
        unbound_keep = client.post(
            "/api/strategies",
            json={"name": "legacy overlay", "spec": {"name": "thrifty", "prefer_damage": 0.41}},
        )
        assert unbound_keep.status_code == 200, unbound_keep.text
        updated_unbound = client.post(
            "/api/strategies",
            json={
                "id": unbound_keep.json()["id"],
                "name": "legacy overlay edited",
                "spec": {"name": "thrifty", "prefer_damage": 0.42},
            },
        )
        assert updated_unbound.status_code == 200, updated_unbound.text
        assert updated_unbound.json()["id"] == unbound_keep.json()["id"]
        assert not updated_unbound.json().get("deck_id")
        client.delete(f"/api/strategies/{unbound_keep.json()['id']}")
        override = client.post(
            "/api/simulate",
            json={
                "deck_a_id": "seed-a",
                "deck_b_id": "seed-b",
                "games": 2,
                "seed": 1,
                "strategy_b": "nuzzle",
            },
        )
        assert override.status_code == 200, override.text
        assert override.json()["strategies"]["b"]["name"] == "nuzzle"
        saved = client.post(
            "/api/strategies",
            json={
                "name": "Set A · thrifty tweak",
                "deck_id": "seed-a",
                "spec": {"name": "thrifty", "prefer_damage": 0.41, "prefer_status": 0.22},
            },
        )
        assert saved.status_code == 200, saved.text
        seed_a_plan = client.get("/api/decks/seed-a").json()
        row = next(item for item in seed_a_plan["strategies"] if item["id"] == saved.json()["id"])
        assert row["name"] == "Set A · thrifty tweak"
        assert row["source"] == "user"
        assert row["deck_id"] == "seed-a"
        damage = next(pref for pref in row["preferences"] if pref["id"] == "prefer_damage")
        assert damage["value"] == 0.41
        seed_b_plan = client.get("/api/decks/seed-b").json()
        assert all(item["id"] != saved.json()["id"] for item in seed_b_plan["strategies"])
        made_default = client.post(
            "/api/decks/seed-a/default-strategy",
            json={"strategy_id": saved.json()["id"]},
        )
        assert made_default.status_code == 200, made_default.text
        assert made_default.json()["default_strategy_id"] == saved.json()["id"]
        default_sim = client.post(
            "/api/simulate",
            json={"deck_a_id": "seed-a", "deck_b_id": "seed-b", "games": 2, "seed": 1},
        )
        assert default_sim.status_code == 200, default_sim.text
        assert default_sim.json()["strategies"]["a"]["prefer_damage"] == 0.41
        assert default_sim.json()["strategy_ids"]["a"] == saved.json()["id"]
        listed_ids = client.get("/api/simulations").json()
        latest_ids = next(row for row in listed_ids if row["id"] == default_sim.json()["id"])
        assert latest_ids["deck_a_id"] == "seed-a"
        assert latest_ids["deck_b_id"] == "seed-b"
        deleted = client.delete(f"/api/strategies/{saved.json()['id']}")
        assert deleted.status_code == 200, deleted.text
        seed_a_cleared = client.get("/api/decks/seed-a").json()
        assert seed_a_cleared["default_strategy_id"] == "thrifty"
        assert all(item["id"] != saved.json()["id"] for item in seed_a_cleared["strategies"])


def test_locked_strategy_binds_to_the_cell_deck(tmp_path, monkeypatch):
    with _client(tmp_path, monkeypatch) as client:
        client.post("/api/auth/register", json={"email": "kid-play@example.com", "password": "play"})
        deck_a = client.post("/api/decks", json={"name": "Play A", "cards": [{"name": "Cubone"}]}).json()
        deck_b = client.post("/api/decks", json={"name": "Play B", "cards": [{"name": "Cubone"}]}).json()
        assert deck_a["default_strategy_id"] == "balanced"
        created = client.post(
            "/api/lab/experiments",
            json={
                "question": "bind lock",
                "games": 2,
                "seed": 3,
                "cells": [
                    {
                        "id": "bind-run",
                        "title": "saved play",
                        "deck_a_id": deck_a["id"],
                        "deck_b_id": deck_b["id"],
                        "strategy_b": {"name": "balanced", "prefer_damage": 0.22},
                    }
                ],
            },
        )
        assert created.status_code == 200, created.text
        exp_id = created.json()["id"]
        locked = client.post(f"/api/lab/experiments/{exp_id}/lock", json={"cell_id": "bind-run"})
        assert locked.status_code == 200, locked.text
        sid = locked.json()["strategy"]["id"]
        assert locked.json()["strategy"]["deck_id"] == deck_b["id"]
        refreshed_b = client.get(f"/api/decks/{deck_b['id']}").json()
        refreshed_a = client.get(f"/api/decks/{deck_a['id']}").json()
        assert any(row["id"] == sid for row in refreshed_b["strategies"])
        assert not any(row["id"] == sid for row in refreshed_a["strategies"])
        unbound = client.post(
            "/api/strategies",
            json={"name": "legacy overlay", "spec": {"name": "balanced", "prefer_damage": 0.31}},
        )
        assert unbound.status_code == 200, unbound.text
        legacy_id = unbound.json()["id"]
        custom = client.get(f"/api/decks/{deck_a['id']}").json()
        assert any(row["id"] == legacy_id for row in custom["strategies"])


def test_lab_run_names_the_saved_deck_default(tmp_path, monkeypatch):
    with _client(tmp_path, monkeypatch) as client:
        client.post("/api/auth/register", json={"email": "kid-lab-default@example.com", "password": "play"})
        deck_a = client.post("/api/decks", json={"name": "Lab A", "cards": [{"name": "Cubone"}]}).json()
        deck_b = client.post("/api/decks", json={"name": "Lab B", "cards": [{"name": "Cubone"}]}).json()
        saved = client.post(
            "/api/strategies",
            json={"name": "Lab B saved", "deck_id": deck_b["id"], "spec": {"name": "balanced", "prefer_damage": 0.27}},
        )
        assert saved.status_code == 200, saved.text
        pinned = client.post(
            f"/api/decks/{deck_b['id']}/default-strategy",
            json={"strategy_id": saved.json()["id"]},
        )
        assert pinned.status_code == 200, pinned.text
        created = client.post(
            "/api/lab/experiments",
            json={
                "question": "use saved default",
                "games": 2,
                "seed": 3,
                "cells": [
                    {
                        "id": "default-run",
                        "title": "saved default",
                        "deck_a_id": deck_a["id"],
                        "deck_b_id": deck_b["id"],
                    }
                ],
            },
        )
        assert created.status_code == 200, created.text
        ran = client.post(f"/api/lab/experiments/{created.json()['id']}/run", json={})
        assert ran.status_code == 200, ran.text
        attempt = ran.json()["attempts"][0]
        assert attempt["strategy_labels"]["b"] == "Lab B saved"
        assert "strategy_b" not in (attempt.get("input") or {})


def test_old_saved_default_still_loads_after_many_newer_plans(tmp_path, monkeypatch):
    with _client(tmp_path, monkeypatch) as client:
        client.post("/api/auth/register", json={"email": "kid-many@example.com", "password": "play"})
        deck = client.post("/api/decks", json={"name": "Many plans", "cards": [{"name": "Cubone"}]}).json()
        first = client.post(
            "/api/strategies",
            json={"name": "First default", "deck_id": deck["id"], "spec": {"name": "balanced", "prefer_damage": 0.11}},
        ).json()
        pinned = client.post(f"/api/decks/{deck['id']}/default-strategy", json={"strategy_id": first["id"]})
        assert pinned.status_code == 200, pinned.text
        for i in range(51):
            made = client.post(
                "/api/strategies",
                json={"name": f"Later {i}", "deck_id": deck["id"], "spec": {"name": "balanced", "prefer_damage": 0.2}},
            )
            assert made.status_code == 200, made.text
        seen = client.get(f"/api/decks/{deck['id']}").json()
        assert seen["default_strategy_id"] == first["id"]
        assert any(row["id"] == first["id"] for row in seen["strategies"])


def test_admin_lock_stays_on_the_set_owner(tmp_path, monkeypatch):
    with _client(tmp_path, monkeypatch) as client:
        client.post("/api/auth/register", json={"email": "kid-lock-owner@example.com", "password": "play"})
        deck_a = client.post("/api/decks", json={"name": "Kid A", "cards": [{"name": "Cubone"}]}).json()
        deck_b = client.post("/api/decks", json={"name": "Kid B", "cards": [{"name": "Cubone"}]}).json()
        client.post("/api/auth/logout")
        login = client.post("/api/auth/login", json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD})
        assert login.status_code == 200
        created = client.post(
            "/api/lab/experiments",
            json={
                "question": "admin lock owner",
                "games": 2,
                "seed": 3,
                "cells": [
                    {
                        "id": "owner-run",
                        "title": "kid lock",
                        "deck_a_id": deck_a["id"],
                        "deck_b_id": deck_b["id"],
                        "strategy_b": {"name": "balanced", "prefer_damage": 0.28},
                    }
                ],
            },
        )
        assert created.status_code == 200, created.text
        locked = client.post(f"/api/lab/experiments/{created.json()['id']}/lock", json={"cell_id": "owner-run"})
        assert locked.status_code == 200, locked.text
        sid = locked.json()["strategy"]["id"]
        pinned = client.post(f"/api/decks/{deck_b['id']}/default-strategy", json={"strategy_id": sid})
        assert pinned.status_code == 200, pinned.text
        client.post("/api/auth/logout")
        kid = client.post("/api/auth/login", json={"email": "kid-lock-owner@example.com", "password": "play"})
        assert kid.status_code == 200
        seen = client.get(f"/api/decks/{deck_b['id']}").json()
        assert seen["default_strategy_id"] == sid
        assert any(row["id"] == sid for row in seen["strategies"])


def test_admin_saved_plan_stays_on_the_set_owner(tmp_path, monkeypatch):
    with _client(tmp_path, monkeypatch) as client:
        client.post("/api/auth/register", json={"email": "kid-plan@example.com", "password": "play"})
        deck = client.post("/api/decks", json={"name": "Kid Cubone", "cards": [{"name": "Cubone"}]}).json()
        client.post("/api/auth/logout")
        login = client.post("/api/auth/login", json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD})
        assert login.status_code == 200
        saved = client.post(
            "/api/strategies",
            json={
                "name": "Kid Cubone tweak",
                "deck_id": deck["id"],
                "spec": {"name": "balanced", "prefer_damage": 0.33},
            },
        )
        assert saved.status_code == 200, saved.text
        pinned = client.post(
            f"/api/decks/{deck['id']}/default-strategy",
            json={"strategy_id": saved.json()["id"]},
        )
        assert pinned.status_code == 200, pinned.text
        client.post("/api/auth/logout")
        kid = client.post("/api/auth/login", json={"email": "kid-plan@example.com", "password": "play"})
        assert kid.status_code == 200
        seen = client.get(f"/api/decks/{deck['id']}").json()
        assert seen["default_strategy_id"] == saved.json()["id"]
        assert any(row["id"] == saved.json()["id"] for row in seen["strategies"])
        client.post("/api/auth/logout")
        client.post("/api/auth/login", json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD})
        other = client.post("/api/decks", json={"name": "Admin Cubone", "cards": [{"name": "Cubone"}]}).json()
        labeled = client.post(
            "/api/simulate",
            json={
                "deck_a_id": deck["id"],
                "deck_b_id": other["id"],
                "games": 2,
                "seed": 1,
                "strategy_a": saved.json()["id"],
            },
        )
        assert labeled.status_code == 200, labeled.text
        listed = next(row for row in client.get("/api/simulations").json() if row["id"] == labeled.json()["id"])
        assert listed["strategy_a"] == "Kid Cubone tweak"
        deleted = client.delete(f"/api/strategies/{saved.json()['id']}")
        assert deleted.status_code == 200, deleted.text
        client.post("/api/auth/logout")
        client.post("/api/auth/login", json={"email": "kid-plan@example.com", "password": "play"})
        cleared = client.get(f"/api/decks/{deck['id']}").json()
        assert all(row["id"] != saved.json()["id"] for row in cleared["strategies"])


def test_rebinding_a_saved_plan_clears_the_old_set_default(tmp_path, monkeypatch):
    with _client(tmp_path, monkeypatch) as client:
        client.post("/api/auth/register", json={"email": "kid-rebind@example.com", "password": "play"})
        deck_a = client.post("/api/decks", json={"name": "Rebind A", "cards": [{"name": "Cubone"}]}).json()
        deck_b = client.post("/api/decks", json={"name": "Rebind B", "cards": [{"name": "Cubone"}]}).json()
        saved = client.post(
            "/api/strategies",
            json={"name": "A default", "deck_id": deck_a["id"], "spec": {"name": "balanced", "prefer_damage": 0.31}},
        )
        assert saved.status_code == 200, saved.text
        pinned = client.post(
            f"/api/decks/{deck_a['id']}/default-strategy",
            json={"strategy_id": saved.json()["id"]},
        )
        assert pinned.status_code == 200, pinned.text
        moved = client.post(
            "/api/strategies",
            json={
                "id": saved.json()["id"],
                "name": "A default",
                "deck_id": deck_b["id"],
                "spec": {"name": "balanced", "prefer_damage": 0.31},
            },
        )
        assert moved.status_code == 200, moved.text
        assert moved.json()["deck_id"] == deck_b["id"]
        old = client.get(f"/api/decks/{deck_a['id']}").json()
        assert old["default_strategy_id"] != saved.json()["id"]
        assert all(row["id"] != saved.json()["id"] for row in old["strategies"])
        new = client.get(f"/api/decks/{deck_b['id']}").json()
        assert any(row["id"] == saved.json()["id"] for row in new["strategies"])
        overlay = client.post(
            "/api/strategies",
            json={"name": "shared default", "spec": {"name": "balanced", "prefer_damage": 0.29}},
        )
        assert overlay.status_code == 200, overlay.text
        pinned_overlay = client.post(
            f"/api/decks/{deck_a['id']}/default-strategy",
            json={"strategy_id": overlay.json()["id"]},
        )
        assert pinned_overlay.status_code == 200, pinned_overlay.text
        bound_overlay = client.post(
            "/api/strategies",
            json={
                "id": overlay.json()["id"],
                "name": "shared default",
                "deck_id": deck_b["id"],
                "spec": {"name": "balanced", "prefer_damage": 0.29},
            },
        )
        assert bound_overlay.status_code == 200, bound_overlay.text
        cleared_overlay = client.get(f"/api/decks/{deck_a['id']}").json()
        assert cleared_overlay["default_strategy_id"] != overlay.json()["id"]
