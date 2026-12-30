import mysql.connector
import streamlit as st

DB_PASSWORD = "bava@3939"  # or change in the sidebar
TYPES = ["Fire", "Water", "Grass", "Electric", "Rock"]
BEATS = {
    "Fire": "Grass",
    "Water": "Fire",
    "Grass": "Water",
    "Electric": "Water",
    "Rock": "Fire",
}


class Creature:
    def __init__(self, no, name, ctype, hp, attack, defence, speed, evolves_to):
        self.no = no
        self.name = name
        self.ctype = ctype
        self.hp = int(hp)
        self.attack = int(attack)
        self.defence = int(defence)
        self.speed = int(speed)
        self.evolves_to = evolves_to

    def total(self):
        return self.hp + self.attack + self.defence + self.speed


class CreatureDatabase:
    def __init__(self, password):
        self.conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password=password,
            database="creature_index",
        )

    def make_creature(self, row):
        return Creature(
            row["no"], row["name"], row["ctype"], row["hp"],
            row["attack"], row["defence"], row["speed"], row["evolves_to"]
        )

    def get_all(self):
        cur = self.conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM creatures ORDER BY no")
        rows = cur.fetchall()
        cur.close()
        return [self.make_creature(r) for r in rows]

    def search(self, text, ctype):
        cur = self.conn.cursor(dictionary=True)
        sql = "SELECT * FROM creatures WHERE 1=1"
        params = []
        if text.strip():
            sql += " AND (no = %s OR name LIKE %s)"
            params.extend([text.strip(), f"%{text.strip()}%"])
        if ctype != "All":
            sql += " AND ctype = %s"
            params.append(ctype)
        cur.execute(sql + " ORDER BY no", tuple(params))
        rows = cur.fetchall()
        cur.close()
        return [self.make_creature(r) for r in rows]

    def add_creature(self, no, name, ctype, hp, attack, defence, speed, evolves_to):
        cur = self.conn.cursor()
        try:
            cur.execute(
                "INSERT INTO creatures (no, name, ctype, hp, attack, defence, speed, evolves_to) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
                (no, name, ctype, hp, attack, defence, speed, evolves_to),
            )
            self.conn.commit()
            return True, ""
        except mysql.connector.Error as e:
            self.conn.rollback()
            return False, str(e)
        finally:
            cur.close()

    def update_creature(self, no, name, ctype, hp, attack, defence, speed, evolves_to):
        cur = self.conn.cursor()
        try:
            cur.execute(
                "UPDATE creatures SET name=%s, ctype=%s, hp=%s, attack=%s, "
                "defence=%s, speed=%s, evolves_to=%s WHERE no=%s",
                (name, ctype, hp, attack, defence, speed, evolves_to, no),
            )
            self.conn.commit()
            return True, ""
        except mysql.connector.Error as e:
            self.conn.rollback()
            return False, str(e)
        finally:
            cur.close()

    def delete_creature(self, no):
        cur = self.conn.cursor()
        try:
            cur.execute("DELETE FROM team WHERE creature_no = %s", (no,))
            cur.execute("DELETE FROM creatures WHERE no = %s", (no,))
            self.conn.commit()
            return True, ""
        except mysql.connector.Error as e:
            self.conn.rollback()
            return False, str(e)
        finally:
            cur.close()

    def get_team(self):
        cur = self.conn.cursor(dictionary=True)
        cur.execute(
            "SELECT t.slot, c.* FROM team t "
            "JOIN creatures c ON t.creature_no = c.no ORDER BY t.slot"
        )
        rows = cur.fetchall()
        cur.close()
        return [(r["slot"], self.make_creature(r)) for r in rows]

    def save_slot(self, slot, no):
        cur = self.conn.cursor()
        try:
            cur.execute("REPLACE INTO team (slot, creature_no) VALUES (%s, %s)", (slot, no))
            self.conn.commit()
            return True, ""
        except mysql.connector.Error as e:
            self.conn.rollback()
            return False, str(e)
        finally:
            cur.close()

    def remove_slot(self, slot):
        cur = self.conn.cursor()
        cur.execute("DELETE FROM team WHERE slot = %s", (slot,))
        self.conn.commit()
        cur.close()


def battle(c1, c2):
    first, second = (c1, c2) if c1.speed >= c2.speed else (c2, c1)
    hp1, hp2 = first.hp, second.hp
    log = [f"Battle: {c1.name} ({c1.ctype}) vs {c2.name} ({c2.ctype})"]
    turn = 0

    while hp1 > 0 and hp2 > 0:
        turn += 1
        for attacker, defender, is_first in [(first, second, True), (second, first, False)]:
            super_eff = BEATS.get(attacker.ctype) == defender.ctype
            dmg = max(1, attacker.attack - (defender.defence // 2)) * (2 if super_eff else 1)
            if is_first:
                hp2 = max(0, hp2 - dmg)
                rem = hp2
            else:
                hp1 = max(0, hp1 - dmg)
                rem = hp1
            eff = " (super effective)" if super_eff else ""
            log.append(f"Turn {turn}: {attacker.name} attacks for {dmg}{eff}. {defender.name} HP: {rem}")
            if rem == 0:
                log.append(f"{defender.name} fainted. Winner: {attacker.name} in {turn} turns")
                return log
    return log


def load_creature_into_edit_form(creature):
    st.session_state["edit_loaded_no"] = creature.no
    st.session_state["edit_name"] = creature.name
    st.session_state["edit_type"] = creature.ctype if creature.ctype in TYPES else TYPES[0]
    st.session_state["edit_hp"] = creature.hp
    st.session_state["edit_atk"] = creature.attack
    st.session_state["edit_def"] = creature.defence
    st.session_state["edit_spd"] = creature.speed
    st.session_state["edit_evo"] = creature.evolves_to


st.title("Creature Index")
password = st.sidebar.text_input("MySQL Password", value=DB_PASSWORD, type="password")

try:
    db = CreatureDatabase(password)
    all_creatures = db.get_all()
except mysql.connector.Error as e:
    st.error(f"DB error: {e}")
    st.stop()

names = {f"{c.no} - {c.name}": c for c in all_creatures}
labels = list(names.keys())

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(
    ["Search", "Compare", "Evolution", "Battle", "Team", "Manage Creatures"]
)

with tab1:
    q = st.text_input("Name or number")
    t = st.selectbox("Type", ["All"] + TYPES)
    rows = db.search(q, t)
    st.dataframe([vars(c) | {"total": c.total()} for c in rows])

with tab2:
    a = names[st.selectbox("Creature 1", labels, key="c1")]
    b = names[st.selectbox("Creature 2", labels, index=min(1, len(labels) - 1), key="c2")]
    st.table([
        {"Stat": s, a.name: getattr(a, s), b.name: getattr(b, s)}
        for s in ["hp", "attack", "defence", "speed"]
    ] + [{"Stat": "Total", a.name: a.total(), b.name: b.total()}])
    winner = a.name if a.total() > b.total() else (b.name if b.total() > a.total() else "Tie")
    st.write("Higher total:", winner)

with tab3:
    curr = names[st.selectbox("Creature", labels, key="evo")]
    by_no = {c.no: c for c in all_creatures}
    chain = []
    seen = set()
    while curr and curr.no not in seen:
        seen.add(curr.no)
        chain.append(f"{curr.name} (#{curr.no})")
        curr = by_no.get(curr.evolves_to)
    st.write(" -> ".join(chain))

with tab4:
    f1 = names[st.selectbox("Fighter 1", labels, key="f1")]
    f2 = names[st.selectbox("Fighter 2", labels, index=min(1, len(labels) - 1), key="f2")]
    if st.button("Fight"):
        st.code("\n".join(battle(f1, f2)))

with tab5:
    team = db.get_team()
    st.write(f"Team ({len(team)}/6)")
    for slot, c in team:
        st.write(f"Slot {slot}: #{c.no} {c.name} ({c.ctype})")

    slot = st.selectbox("Slot", [1, 2, 3, 4, 5, 6])
    pick = names[st.selectbox("Creature to save", labels, key="pick")]
    if st.button("Save Slot"):
        ok, err = db.save_slot(slot, pick.no)
        st.success("Saved!") if ok else st.error(err)

    rem = st.selectbox("Remove slot", [1, 2, 3, 4, 5, 6], key="rem")
    if st.button("Remove"):
        db.remove_slot(rem)
        st.rerun()

with tab6:
    st.subheader("Add Creature")
    add_no = st.text_input("Number (3 chars, e.g. 014)", key="add_no")
    add_name = st.text_input("Name", key="add_name")
    add_type = st.selectbox("Type", TYPES, key="add_type")
    add_hp = st.number_input("HP", min_value=1, value=50, key="add_hp")
    add_atk = st.number_input("Attack", min_value=1, value=50, key="add_atk")
    add_def = st.number_input("Defence", min_value=1, value=50, key="add_def")
    add_spd = st.number_input("Speed", min_value=1, value=50, key="add_spd")
    add_evo = st.text_input("Evolves To (number or -)", value="-", key="add_evo")
    if st.button("Add Creature"):
        ok, err = db.add_creature(
            add_no.strip(), add_name.strip(), add_type,
            int(add_hp), int(add_atk), int(add_def), int(add_spd), add_evo.strip() or "-"
        )
        if ok:
            st.success("Creature added!")
            st.rerun()
        else:
            st.error(err)

    st.divider()
    st.subheader("Edit Creature")
    edit_label = st.selectbox("Select creature to edit", labels, key="edit_sel")
    edit_target = names[edit_label]

    col_load, _ = st.columns([1, 3])
    if col_load.button("Edit Selected Creature") or st.session_state.get("edit_loaded_no") != edit_target.no:
        load_creature_into_edit_form(edit_target)

    loaded_no = st.session_state.get("edit_loaded_no")
    if loaded_no:
        st.caption(f"Editing Creature #{loaded_no}")
        edit_name = st.text_input("New Name", key="edit_name")
        edit_type = st.selectbox("New Type", TYPES, key="edit_type")
        edit_hp = st.number_input("New HP", min_value=1, key="edit_hp")
        edit_atk = st.number_input("New Attack", min_value=1, key="edit_atk")
        edit_def = st.number_input("New Defence", min_value=1, key="edit_def")
        edit_spd = st.number_input("New Speed", min_value=1, key="edit_spd")
        edit_evo = st.text_input("New Evolves To", key="edit_evo")

        if st.button("Update Creature"):
            ok, err = db.update_creature(
                loaded_no, edit_name.strip(), edit_type,
                int(edit_hp), int(edit_atk), int(edit_def), int(edit_spd), edit_evo.strip() or "-"
            )
            if ok:
                st.success("Creature updated!")
                st.session_state.pop("edit_loaded_no", None)
                st.rerun()
            else:
                st.error(err)

    st.divider()
    st.subheader("Delete Creature")
    del_target = names[st.selectbox("Select creature to delete", labels, key="del_sel")]
    if st.button("Delete Creature"):
        ok, err = db.delete_creature(del_target.no)
        if ok:
            st.success("Creature deleted!")
            st.rerun()
        else:
            st.error(err)

db.conn.close()