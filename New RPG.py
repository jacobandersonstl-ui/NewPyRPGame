#!/usr/bin/env python3
"""
Steampunk Medieval — Act I (linear text-RPG)
Features:
- GameState storing name, age, title, outfit, stats, health/stamina, money, items
- Validated input helper for choice menus
- Scene functions for Act I (wake up, outfit, workshop, tutorial combat)
- Light combat system: Attack / Item / Run
- Starter item based on selected stat
- Flags that let early choices echo later
"""

from dataclasses import dataclass, field
import random
import textwrap
import sys

# -------------------------
# Utility / Input helpers
# -------------------------
def wrap(text, width=78):
    return textwrap.fill(text, width=width)

def press_enter(prompt="(Press Enter)"):
    input(f"\n{prompt}")

def prompt_choice(prompt, options, allow_text=False):
    """
    options: list of strings (e.g., ["1) Brown", "2) Blue", "3) Red"])
    Returns the chosen option string (normalized).
    allow_text: if True allows freeform text (returns raw)
    """
    opts_map = {}
    print()
    print(wrap(prompt))
    for i, opt in enumerate(options, start=1):
        print(f"  {i}. {opt}")
        opts_map[str(i)] = opt
        opts_map[opt.lower()] = opt
    while True:
        choice = input("\n> ").strip()
        if allow_text and choice != "":
            return choice
        # try direct number
        if choice in opts_map:
            return opts_map[choice]
        # try match ignoring case
        low = choice.lower()
        if low in opts_map:
            return opts_map[low]
        print("Please pick one of the available options (type the number or exact option).")

def prompt_from_list(prompt, valid_values):
    """
    Repeats until user types one of valid_values (strings). Case-insensitive.
    Returns the matched canonical value (from valid_values).
    """
    valid_map = {v.lower(): v for v in valid_values}
    print()
    print(wrap(prompt))
    while True:
        choice = input("\n> ").strip().lower()
        if choice in valid_map:
            return valid_map[choice]
        print("Invalid option. Try again.")

# -------------------------
# Game state
# -------------------------
@dataclass
class GameState:
    name: str = ""
    age: str = ""
    title: str = ""
    shirt: str = ""
    pants: str = ""
    stats: dict = field(default_factory=lambda: {"Strength": 0, "Cunning": 0, "Endurance": 0, "Focus": 0})
    max_health: int = 20
    health: int = 20
    max_stamina: int = 10
    stamina: int = 10
    money: int = 0
    items: dict = field(default_factory=dict)  # item_name -> count
    flags: dict = field(default_factory=dict)  # story flags (e.g., 'found_gear': True)
    starter_item: str = ""

    def add_item(self, name, count=1):
        self.items[name] = self.items.get(name, 0) + count

    def use_item(self, name):
        if self.items.get(name, 0) > 0:
            self.items[name] -= 1
            if self.items[name] <= 0:
                del self.items[name]
            return True
        return False

# -------------------------
# Combat helpers
# -------------------------
def player_attack_damage(gs: GameState):
    base = 2 + gs.stats["Strength"]
    # starter item "Wrist-Repeater" increases base if owned
    if "Wrist-Repeater" in gs.items:
        base += 2
    # Focus increases chance of higher damage - simulated as small bonus
    if gs.stats["Focus"] > 0 and random.random() < (0.1 * gs.stats["Focus"]):
        return random.randint(base, base + 4)
    return random.randint(1, base + 2)

def enemy_attack_damage(enemy):
    return random.randint(enemy['atk_min'], enemy['atk_max'])

def display_status(gs: GameState, enemy=None):
    print("\n" + "-"*40)
    print(f"{gs.name} — HP: {gs.health}/{gs.max_health} | Stamina: {gs.stamina}/{gs.max_stamina} | Money: {gs.money}c")
    if gs.items:
        inv = ", ".join(f"{k} x{v}" for k, v in gs.items.items())
    else:
        inv = "None"
    print(f"Items: {inv}")
    if enemy:
        print(f"{enemy['name']} — HP: {enemy['hp']}")
    print("-"*40)

# -------------------------
# Scenes (Act I)
# -------------------------
def scene_intro(gs: GameState):
    print()
    print(wrap("Hello there, traveller!"))
    gs.name = input("\nWhat is your name? ").strip() or "Traveler"
    print(f"\nNice to meet you, {gs.name}.")

    gs.age = input(f"\nAnd your age, {gs.name}? ").strip() or "Unknown"
    gs.title = input("\nAnd your title? (e.g., Leader, Wanderer, Trader) ").strip() or "Wanderer"

    press_enter("\nNow, your journey begins! (Press Enter to continue)")
    print()
    press_enter(f"You stir awake in your bed. '{gs.name}, GET UP NOW!!' Clearly, Professor Walkford had something important to tell you.")
    press_enter("You get out of bed and start to pick out your outfit.")

def scene_outfit(gs: GameState):
    shirt = prompt_choice("Shirt Choice:", ["Brown", "Blue", "Red"])
    gs.shirt = shirt
    press_enter(f"I put on my favorite {gs.shirt} shirt.")

    pants = prompt_choice("Pants Choice:", ["Brown", "Blue", "Green"])
    gs.pants = pants
    press_enter(f"I put on my {gs.pants} pants.")

    press_enter("I, fully ready for the day, head downstairs, guided by the fresh smell of breakfast at the table.")
    press_enter("I sit next to Professor Walkford, who I am staying with after my parents' death in the war, and we start to chat.")
    print()
    print(wrap("'Sit, my boy, sit.' The Professor said. He is deliberate with his words; you sense both warmth and unspoken concern."))

def scene_choice_stat(gs: GameState):
    print()
    print(wrap("Professor Walkford studies you over the table. 'You need a strength of purpose. Pick what we sharpen first.'"))
    stat = prompt_choice("Which stat do you want to boost? (This will grant a starter item based on your choice.)",
                         ["Strength", "Cunning", "Endurance", "Focus"])
    gs.stats[stat] += 1

    # Set derived health/stamina based on Endurance
    gs.max_health = 20 + gs.stats["Endurance"] * 5
    gs.health = gs.max_health
    gs.max_stamina = 10 + gs.stats["Endurance"] * 2
    gs.stamina = gs.max_stamina

    # Starter item mapping
    starter_map = {
        "Strength": "Wrist-Repeater",   # weapon boost
        "Cunning": "Smoke Vial",        # escape / tactical
        "Endurance": "Reinforced Vest", # passive damage reduction (implemented as lower incoming damage)
        "Focus": "Pocket Chronometer"   # improves dodge/precision
    }
    item = starter_map[stat]
    gs.add_item(item)
    gs.starter_item = item

    print()
    print(wrap(f"Walkford nods once. 'Good. {stat} it is.' He reaches behind a bench and hands you a small package."))
    print(wrap(f"You received: {item}"))
    press_enter("(Press Enter to continue)")

def scene_workshop(gs: GameState):
    print()
    print(wrap("Walkford leads you into his workshop an organised chaos of brass fittings, coils, and half-finished mechanisms."))
    print(wrap("'Your parents… they found something. Not a thing to be trifled with. We won't speak of it yet, but pay attention.'"))
    press_enter("As he speaks, a hurried banging interrupts: someone knocks frantically at the door.")
    print(wrap("A scout bursts in, bleeding from a leg. 'Clockwolf' he breathes, and then collapses."))
    press_enter("Something large crashes and howls nearby. Walkford says: 'Stay back. I'll handle the door.'")

def combat_tutorial_clockwolf(gs: GameState):
    enemy = {
        "name": "Clockwolf Pup",
        "hp": 12,
        "atk_min": 2,
        "atk_max": 4,
        "loot": {"Broken Gear": 1},
    }
    print()
    print(wrap("A Clockwolf; stitched metal and old fur, joints hissing lunges into the workshop entrance. This is your trial."))
    press_enter("Combat tutorial: learn Attack, use Items, or try to Run (Run will fail here).")
    # Combat loop
    while enemy['hp'] > 0 and gs.health > 0:
        display_status(gs, enemy)
        print("\nActions: 1) Attack  2) Item  3) Run")
        action = input("\nChoose an action: ").strip()
        if action in ("1", "attack", "a"):
            # perform attack
            if gs.stamina <= 0:
                print("\nYou're too exhausted to strike effectively.")
                damage = max(1, player_attack_damage(gs) // 2)
            else:
                damage = player_attack_damage(gs)
                gs.stamina = max(0, gs.stamina - 1)
            enemy['hp'] -= damage
            print(f"\nYou attack the {enemy['name']} for {damage} damage!")
        elif action in ("2", "item", "i"):
            # list usable items relevant to combat
            if not gs.items:
                print("\nYou have no items to use.")
            else:
                print("\nItems available:")
                for idx, (iname, count) in enumerate(gs.items.items(), start=1):
                    print(f"  {idx}. {iname} x{count}")
                choice = input("\nUse which item? (number or name, blank to cancel) ").strip()
                if choice == "":
                    print("You decide not to use an item.")
                else:
                    # resolve choice
                    chosen = None
                    # try number
                    try:
                        idx = int(choice) - 1
                        chosen = list(gs.items.keys())[idx]
                    except Exception:
                        # try name match
                        matching = [k for k in gs.items.keys() if k.lower() == choice.lower()]
                        if matching:
                            chosen = matching[0]
                    if chosen is None or chosen not in gs.items:
                        print("Invalid item choice.")
                    else:
                        # Effects for our starter items
                        if chosen == "Smoke Vial":
                            # consume and force next run to succeed
                            gs.use_item(chosen)
                            print("\nYou light the Smoke Vial and throw it a thick cloud blankets the room.")
                            print("The Clockwolf flails, disoriented. You use the chance to evade.")
                            # immediate effect: remove enemy (treat as run success)
                            enemy['hp'] = 0
                            print("You slipped away as the beast coughed and stumbled. (Combat ends)")
                            break
                        elif chosen == "Wrist-Repeater":
                            # weapon use: deal damage
                            dmg = random.randint(3, 6) + gs.stats["Strength"]
                            gs.use_item(chosen)  # single-use weapon
                            enemy['hp'] -= dmg
                            print(f"\nYou fire the Wrist-Repeater for {dmg} damage!")
                        elif chosen == "Reinforced Vest":
                            # Passive; inform player (consumed to patch wounds in tutorial)
                            gs.use_item(chosen)
                            heal = 5
                            gs.health = min(gs.max_health, gs.health + heal)
                            print(f"\nYou strap the Reinforced Vest on and it absorbs some shrapnel you feel steadier (+{heal} HP).")
                        elif chosen == "Pocket Chronometer":
                            gs.use_item(chosen)
                            # give temporary precision bonus: next attack guaranteed high damage
                            dmg = random.randint(4, 8) + gs.stats["Focus"]
                            enemy['hp'] -= dmg
                            print(f"\nYou twist the Chronometer; time feels sharp. You strike for {dmg} damage!")
                        else:
                            print("\nThat item doesn't seem useful right now.")
        elif action in ("3", "run", "r"):
            # This run fails for tutorial
            print("\nYou try to run, but the doorway narrows and the Clockwolf blocks your escape. You can't get past it yet.")
            # enemy gets a free attack below
        else:
            print("\nInvalid action. Type 1, 2, or 3.")
            continue

        # Enemy action if still alive
        if enemy['hp'] > 0:
            # enemy attacks
            e_dmg = enemy_attack_damage(enemy)
            # Reinforced Vest passive if still in items? (We handled vest as one-use above)
            # If player has 'Reinforced Vest' still, reduce incoming by 1 (but vest is usually used earlier)
            reduction = 1 if "Reinforced Vest" in gs.items else 0
            # If player had Pocket Chronometer earlier, that was consumed into attack
            incoming = max(0, e_dmg - reduction)
            # Focus could allow a dodge: small chance
            if gs.stats["Focus"] > 0 and random.random() < 0.05 * gs.stats["Focus"]:
                print("\nYou time the movement perfectly and dodge the Clockwolf's strike!")
            else:
                gs.health -= incoming
                print(f"\nThe {enemy['name']} bites/hits you for {incoming} damage!")
        else:
            print(f"\nThe {enemy['name']} collapses with a sputter of steam and gears.")
            # award loot
            for loot_name, cnt in enemy.get('loot', {}).items():
                gs.add_item(loot_name, cnt)
                gs.flags['found_gear'] = True
                print(f"You pick up: {loot_name} x{cnt}")
            gs.money += 5
            print("You also find a few coins on the scout: 5c")
            return True  # victory

        # check player death
        if gs.health <= 0:
            print("\nYou collapse. Everything goes gray. You did not survive the Clockwolf.")
            return False

    return gs.health > 0

def scene_after_tutorial(gs: GameState, victory: bool):
    if not victory:
        print("\nThe workshop is quiet. Walkford kneels beside you. 'We will not bury you yet.'")
        press_enter("...game over for Act I. (Restart to try again)")
        sys.exit(0)
    print()
    print(wrap("Breath fogs in the workshop. Walkford studies the Clockwolf parts and then the broken gear you found."))
    if gs.flags.get('found_gear'):
        print(wrap("He runs a finger over the gear's notches. 'This symbol… they're getting bolder.'"))
    press_enter("Walkford helps patch you up. 'You did well. We leave at dawn. Get some rest.'")
    # mark Act I completion flag
    gs.flags['act1_complete'] = True
    print("\n-- END OF ACT I --")
    print(wrap("You will head east toward the ruins next. The war is no longer something you read about."))

# -------------------------
# Main game flow
# -------------------------
def main():
    gs = GameState()
    print("\n" + "="*40)
    print("STEAMPUNK MEDIEVAL — Act I (Prototype)")
    print("="*40)
    scene_intro(gs)
    scene_outfit(gs)
    scene_choice_stat(gs)
    scene_workshop(gs)
    victory = combat_tutorial_clockwolf(gs)
    scene_after_tutorial(gs, victory)

    # Final state summary for debugging / player
    print("\nFinal player status (Act I):")
    display_status(gs)
    print("\nFlags:", gs.flags)
    print("\nYou can continue development into Acts II/III from here. Good job getting to the end of Act I!")

if __name__ == "__main__":
    main()
