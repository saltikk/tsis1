from connect import connect
import json

def show_contacts(query=""):
    conn = connect()
    cur = conn.cursor()

    cur.execute("SELECT * FROM search_contacts(%s)", (query,))
    rows = cur.fetchall()

    for row in rows:
        print(row)

    cur.close()
    conn.close()


def filter_by_group(group_name):
    conn = connect()
    cur = conn.cursor()

    cur.execute("""
        SELECT c.name, c.phone, c.email
        FROM contacts c
        JOIN groups g ON c.group_id = g.id
        WHERE g.name = %s
    """, (group_name,))

    rows = cur.fetchall()

    for row in rows:
        print(row)

    cur.close()
    conn.close()


def sort_contacts(option):
    conn = connect()
    cur = conn.cursor()

    if option == "1":
        order = "name"
    elif option == "2":
        order = "birthday"
    else:
        order = "name"

    query = f"SELECT name, phone, email FROM contacts ORDER BY {order}"

    cur.execute(query)
    rows = cur.fetchall()

    for row in rows:
        print(row)

    cur.close()
    conn.close()


def paginate(limit=5):
    conn = connect()
    cur = conn.cursor()

    offset = 0

    while True:
        cur.execute("SELECT * FROM get_contacts_paginated(%s, %s)", (limit, offset))
        rows = cur.fetchall()

        print("\n--- PAGE ---")
        for row in rows:
            print(row)

        cmd = input("next / prev / quit: ")

        if cmd == "next":
            offset += limit
        elif cmd == "prev" and offset >= limit:
            offset -= limit
        elif cmd == "quit":
            break

    cur.close()
    conn.close()

def export_to_json(filename="contacts.json"):
    conn = connect()
    cur = conn.cursor()

    cur.execute("""
        SELECT c.id, c.name, c.email, c.birthday, g.name
        FROM contacts c
        LEFT JOIN groups g ON c.group_id = g.id
    """)

    contacts = cur.fetchall()

    data = []

    for c in contacts:
        cid, name, email, birthday, group = c

        # телефоны
        cur.execute("""
            SELECT phone, type FROM phones
            WHERE contact_id = %s
        """, (cid,))
        phones = cur.fetchall()

        data.append({
            "name": name,
            "email": email,
            "birthday": str(birthday) if birthday else None,
            "group": group,
            "phones": [{"number": p[0], "type": p[1]} for p in phones]
        })

    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)

    cur.close()
    conn.close()

    print("Exported to JSON!")

def import_from_json(filename="contacts.json"):
    conn = connect()
    cur = conn.cursor()

    with open(filename, "r", encoding="utf-8") as f:
        data = json.load(f)

    for contact in data:
        name = contact["name"]
        email = contact["email"]
        birthday = contact["birthday"]
        group = contact["group"]

        # проверка дубликата
        cur.execute("SELECT * FROM contacts WHERE name = %s", (name,))
        existing = cur.fetchone()

        if existing:
            choice = input(f"{name} exists. skip / overwrite? ")

            if choice == "skip":
                continue
            elif choice == "overwrite":
                cur.execute("DELETE FROM contacts WHERE name = %s", (name,))

        # вставка контакта
        cur.execute(
            "INSERT INTO contacts(name, email, birthday) VALUES (%s, %s, %s) RETURNING id",
            (name, email, birthday)
        )
        cid = cur.fetchone()[0]

        # группа
        if group:
            cur.execute("CALL move_to_group(%s, %s)", (name, group))

        # телефоны
        for p in contact["phones"]:
            cur.execute(
                "INSERT INTO phones(contact_id, phone, type) VALUES (%s, %s, %s)",
                (cid, p["number"], p["type"])
            )

    conn.commit()
    cur.close()
    conn.close()

    print("Imported from JSON!")


def menu():
    while True:
        print("""
        ===== PHONEBOOK MENU =====
        1. Search (name/email/phone)
        2. Filter by group
        3. Sort contacts
        4. Pagination
        5. Export to JSON
        6. Import from JSON
        7. Exit
        """)

        choice = input("Choose: ")

        if choice == "1":
            q = input("Enter search: ")
            show_contacts(q)

        elif choice == "2":
            g = input("Enter group (Family/Work/Friend/Other): ")
            filter_by_group(g)

        elif choice == "3":
            print("1 - by name")
            print("2 - by birthday")
            opt = input("Choose: ")
            sort_contacts(opt)

        elif choice == "4":
            paginate()

        elif choice == "5":
            export_to_json()

        elif choice == "6":
            import_from_json()

        elif choice == "7":
            break

        else:
            print("Invalid")


menu()