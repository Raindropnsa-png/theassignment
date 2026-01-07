from random import randint
from sys import exit

# hero with inventory / coins / sigil
class Hero:
    def __init__(self):
        self.key = None
        self.inventory = []
        self.coins = 1
        self.sigil = None

    def add_item(self, item):
        if item not in self.inventory:
            self.inventory.append(item)
            print(f"You take the {item}.")
        else:
            print("You already have that.")

# global hero and map placeholder
Trapped = Hero()
GAME_MAP = None

# MENU HELPER

def prompt_menu(prompt, options):
    while True:
        print("\n" + prompt)
        print("\nAvailable actions:")
        for i, opt in enumerate(options, 1):
            print(f"{i}. {opt['label']}")

        print("\nI. Inventory   Q. Quit   R. Restart")
        choice = input("> ").lower().strip()

        if choice in ("i", "inventory"):
            return ("global", "inventory")
        if choice in ("q", "quit", "exit"):
            return ("global", "exit")
        if choice in ("r", "restart"):
            return ("global", "restart")

        if choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(options):
                return options[idx]["result"]

        print("Invalid choice. Pick a number.")

class Sigil:
    def __init__(self):
        self.activated = False

def reset_hero():
    global Trapped
    Trapped = Hero()

# simple menu/prompt helper with global commands (inventory, quit, restart)
def prompt_menu(prompt, options):
    """
    prompt: string to display above the menu
    options: list of dicts with 'label', 'keywords', 'result'
    Returns either an option's 'result' or a tuple ('global', action).
    """
    while True:
        print("\n" + prompt)
        print("\nAvailable actions:")
        for i, opt in enumerate(options, start=1):
            print(f"{i}. {opt['label']}")
        print("H. help")
        print("I. inventory")
        print("Q. quit")
        print("R. restart")
        raw = input("\nEnter a number or a command:\n> ").lower().strip()

        if raw in ("h", "help", "options"):
            continue
        if raw in ("i", "inventory"):
            return ("global", "inventory")
        if raw in ("q", "quit", "exit"):
            return ("global", "exit")
        if raw in ("r", "restart"):
            return ("global", "restart")

        if raw.isdigit():
            idx = int(raw) - 1
            if 0 <= idx < len(options):
                return options[idx]["result"]
            else:
                print("That number isn't listed. Try again.")
                continue

        for opt in options:
            for kw in opt.get("keywords", []):
                if raw == kw or kw in raw:
                    return opt["result"]

        print("I don't understand that. Type the number or one of the listed phrases.")

# base scene and game over
class Scene:
    name = "Scene"
    descrip = ""

    def enter(self):
        print(f"\n== {self.name} ==")
        print(self.descrip)

    def action(self):
        raise NotImplementedError


class GameOver(Scene):
    name = "You are lost forever..."
    descrip = "The fog closes in."

    def action(self):
        return "exit"

class Wraith:
    def __init__(self):
        self.stamina = 10
        self.present = True

    def report(self):
        s = self.stamina
        if s > 6:
            print("The Wraith looms, strong and whispering.")
        elif s > 3:
            print("The Wraith flickers and shrieks.")
        elif s > 0:
            print("The Wraith is unraveling!")
        else:
            print("The Wraith dissolves into mist.")

    def fight(self):
        print("\nA Wraith emerges from the fog!")

        while self.stamina > 0:
            options = []

            if "flashlight" in Trapped.inventory:
                options.append({
                    "label": "Shine the flashlight",
                    "result": "flash"
                })

            if "sword" in Trapped.inventory:
                options.append({
                    "label": "Strike with the sword",
                    "result": "sword"
                })

            options.append({
                "label": "Flee",
                "result": "flee"
            })

            picked = prompt_menu("The Wraith drifts closer.", options)

            if isinstance(picked, tuple):
                return picked

            if picked == "flash":
                print("Light burns through the Wraith!")
                self.stamina -= 2

            elif picked == "sword":
                dmg = randint(3, 6)
                print(f"You slash for {dmg} damage!")
                self.stamina -= dmg

            elif picked == "flee":
                print("You escape into the fog!")
                return "path"

            self.report()

        print("\nThe Wraith is defeated!")
        reward = randint(50, 150)
        Trapped.coins += reward
        print(f"You collect {reward} coins.")
        return "path"

# starting path scene
class DirtPath(Scene):
    name = "Dirt Path"
    descrip = ("The forest is cold and silent. Mist clings to your skin like ice.\n"
               "A dirt path winds between crooked trees.\n"
               "Paths split ahead: cobblestone to the right, a shack to the left, and a faint light north where something ancient might hide.\n"
               "Something moves in the fog...")

    def __init__(self):
        self.wraith = Wraith()

    def action(self):
        if self.wraith.present and not any(i in Trapped.inventory for i in ("sword", "flashlight")):
            print("\nA Wraith blocks your path — you must run!")
            return "weapons"

        if self.wraith.present:
            self.wraith.present = False
            return self.wraith.fight()

        options = [
            {"label": "Go to the shack", "result": "weapons"},
            {"label": "Go to the rock garden", "result": "rock"},
            {"label": "Go to the shrine", "result": "shrine"},
            {"label": "Go to the bridge", "result": "bridge"},
            {"label": "Enter the fog tunnels", "result": "cave"},
        ]

        picked = prompt_menu(self.descrip, options)
        if isinstance(picked, tuple):
            return picked
        return picked

        while True:
            picked = prompt_menu(self.descrip, options)
            if isinstance(picked, tuple) and picked[0] == "global":
                if picked[1] == "inventory":
                    print("You carry:", Trapped.inventory)
                    print("Coins:", Trapped.coins)
                    continue
                if picked[1] == "exit":
                    return "exit"
                if picked[1] == "restart":
                    return "restart"
            if picked == "look":
                print(self.descrip)
                continue
            return picked

# weapons cache scene
class WeaponsCache(Scene):

    name = "Abandoned Supply Shack"
    descrip = (
        "A collapsing wooden shack leans in the fog.\n"
        "Inside lies an old pack, a metal flashlight, and an iron sword with a faint otherworldly glow.\n"
        "Dust coats everything; someone abandoned these long ago."
    )
    def action(self):
        while True:
            options = []

            if "flashlight" not in Trapped.inventory:
                options.append({"label": "Take flashlight", "result": "flashlight"})
            if "sword" not in Trapped.inventory:
                options.append({"label": "Take sword", "result": "sword"})

            options.append({"label": "Leave", "result": "path"})

            picked = prompt_menu(self.descrip, options)

            if isinstance(picked, tuple):
                return picked

            if picked in ("flashlight", "sword"):
                Trapped.add_item(picked)
            elif picked == "path":
                return "path"

# rock garden scene with bribeable sprite
class RockGarden(Scene):
    name = "Rock Garden"
    descrip = ("A small iron gate blocks the stones. A combination lock awaits a 3-digit code.\n"
               "Dozens of stones lie scattered, some carved with symbols.\n"
               "Faint giggles echo in the rock garden, and you remember folk tales that told of sprites that trade secrets for shiny coins.")
    descrip2 = ("Dozens of stones lie scattered, some carved with symbols.\nOne stone has a scythe and a golden coin engraved on it...")

    def __init__(self):
        self.gatelocked = True
        self.keycode_val = randint(1, 5) * 111
        self.key = "iron key"
        self.rock_has_key = True

    def keycode(self):
        while self.gatelocked:
            print("Enter a 3-digit number (each digit 1–5), or type 'leave' to step back:")
            response = input("> ").strip().lower()
            if response in ("leave", "exit", "back"):
                return
            if not response.isdigit():
                print("Numbers only.")
                continue
            code = int(response)
            if code == self.keycode_val:
                print("The rusted gate groans open...")
                self.gatelocked = False
                print(self.descrip2)
            elif code > self.keycode_val:
                print("Too high.")
            else:
                print("Too low.")

    def take_key(self):
        while True:
            response = input("> ").lower().strip()
            if "take" in response or "pick" in response:
                print("You take the ancient iron key.")
                Trapped.key = self.key
                self.key = None
                self.rock_has_key = False
                return
            else:
                print("What do you want to do? (say 'take key')")

    def action(self):
        if self.gatelocked:
            self.keycode()

        while True:
            options = [
                {"label": "look", "keywords": ["look", "examine"], "result": "look"},
                {"label": "flip a stone (take key if present)", "keywords": ["rock", "flip", "take key", "take"], "result": "take_key"},
                {"label": "ask the sprites (bribe 5 coins)", "keywords": ["sprite", "bribe", "help"], "result": "sprite"},
                {"label": "leave (back to path)", "keywords": ["leave", "exit", "back"], "result": "path"},
            ]
            picked = prompt_menu(self.descrip if self.gatelocked else self.descrip2, options)
            if isinstance(picked, tuple) and picked[0] == "global":
                if picked[1] == "inventory":
                    print("You carry:", Trapped.inventory)
                    print("Coins:", Trapped.coins)
                    continue
                if picked[1] == "exit":
                    return "exit"
                if picked[1] == "restart":
                    return "restart"
            if picked == "look":
                print(self.descrip if self.gatelocked else self.descrip2)
                continue
            if picked == "take_key":
                if self.rock_has_key and not self.gatelocked:
                    print("You flip a weathered stone and find an iron key beneath it!")
                    self.take_key()
                elif self.gatelocked:
                    print("The gate is locked — you can't reach the stones yet.")
                else:
                    print("There is nothing under the rocks now.")
                continue
            if picked == "sprite":
                if Trapped.coins >= 5:
                    print("A tiny forest sprite flickers into view.")
                    print("It accepts your five coins and whispers a secret...")
                    Trapped.coins -= 5
                    print(f"'The code is {self.keycode_val}, child of the fog.'")
                else:
                    print("Not enough coins.")
                continue
            if picked == "path":
                return "path"

# shrine of echoes (gives rune + sigil)
class ShrineOfEchoes(Scene):
    name = "Shrine of Echoes"
    descrip = ("A ring of stone surrounds a weathered altar tucked beneath leaning trees.\n"
               "Faint voices echo... an ancient rune hums with power.")

    def __init__(self):
        self.rune_taken = False
        self.sigil_taken = False

    def action(self):
        while True:
            options = [
                {"label": "look / examine altar", "keywords": ["look", "examine"], "result": "look"},
                {"label": "listen to the voices", "keywords": ["listen", "voice", "hear"], "result": "listen"},
                {"label": "resist / take the rune and sigil", "keywords": ["resist", "steady", "hold", "take rune", "take sigil"], "result": "resist"},
                {"label": "follow (be lost)", "keywords": ["follow", "go", "chase"], "result": "follow"},
                {"label": "leave (back to path)", "keywords": ["leave", "exit", "back"], "result": "path"},
            ]
            picked = prompt_menu(self.descrip, options)
            if isinstance(picked, tuple) and picked[0] == "global":
                if picked[1] == "inventory":
                    print("You carry:", Trapped.inventory)
                    print("Coins:", Trapped.coins)
                    continue
                if picked[1] == "exit":
                    return "exit"
                if picked[1] == "restart":
                    return "restart"
            if picked == "look":
                print(self.descrip)
                continue
            if picked == "listen":
                if not self.rune_taken:
                    print("The altar whispers temptations.\nFollow, and be lost. Resist, and learn.")
                else:
                    print("Only echoes remain.")
                continue
            if picked == "resist":
                if not self.rune_taken:
                    print("You steady your breath. The altar accepts your calm.")
                    Trapped.add_item("rune")
                    self.rune_taken = True
                    print("You find a folded metal sigil.")
                    Trapped.add_item("sigil")
                    Trapped.sigil = Sigil()
                    self.sigil_taken = True
                else:
                    print("You already took the rune.")
                continue
            if picked == "follow":
                print("The stones spin. Your vision blurs.\nYou awaken elsewhere...")
                return "path"
            if picked == "path":
                return "path"

# fallen bridge (place sigil)
class FallenBridge(Scene):
    name = "Fallen Bridge"
    descrip = ("A shattered bridge hangs over a ravine.\nFog swirls below. Something important must be set here.")

    def __init__(self):
        self.wraith = Wraith()
        self.sigil_on_bridge = None

    def action(self):
        if self.wraith.present:
            print("A wraith materializes on the broken planks!")
            self.wraith.present, where = self.wraith.fight(self.wraith.stamina, self.wraith.present)
            return where

        while True:
            options = [
                {"label": "look", "keywords": ["look", "examine"], "result": "look"},
                {"label": "place sigil on bridge", "keywords": ["sigil", "place", "put sigil"], "result": "place"},
                {"label": "go back to path", "keywords": ["down", "back", "return", "leave"], "result": "path"},
            ]
            picked = prompt_menu(self.descrip, options)
            if isinstance(picked, tuple) and picked[0] == "global":
                if picked[1] == "inventory":
                    print("You carry:", Trapped.inventory)
                    print("Coins:", Trapped.coins)
                    continue
                if picked[1] == "exit":
                    return "exit"
                if picked[1] == "restart":
                    return "restart"
            if picked == "look":
                print(self.descrip)
                continue
            if picked == "place":
                if Trapped.sigil:
                    print("You lay the sigil on the bridge.")
                    Trapped.sigil.activated = True
                    self.sigil_on_bridge = Trapped.sigil
                    if "sigil" in Trapped.inventory:
                        try:
                            Trapped.inventory.remove("sigil")
                        except ValueError:
                            pass
                    Trapped.sigil = None
                    print("The sigil pulses with power.")
                else:
                    print("You do not have a sigil to place.")
                continue
            if picked == "path":
                return "path"

# fog tunnels (final escape)
class FogTunnels(Scene):
    name = "Fog Tunnels"
    descrip = ("Five fog tunnels lie ahead. Only one leads out. Choose carefully.")

    def action(self):
        correct = randint(1, 5)
        while True:
            options = [
                {"label": "look", "keywords": ["look", "examine"], "result": "look"},
                {"label": "enter a tunnel (choose 1–5)", "keywords": ["enter", "go", "tunnel", "1", "2", "3", "4", "5"], "result": "enter"},
                {"label": "leave (back to path)", "keywords": ["leave", "exit", "back"], "result": "path"},
            ]
            picked = prompt_menu(self.descrip, options)
            if isinstance(picked, tuple) and picked[0] == "global":
                if picked[1] == "inventory":
                    print("You carry:", Trapped.inventory)
                    print("Coins:", Trapped.coins)
                    continue
                if picked[1] == "exit":
                    return "exit"
                if picked[1] == "restart":
                    return "restart"
            if picked == "look":
                print(self.descrip)
                continue
            if picked == "enter":
                while True:
                    choice_text = input("Which tunnel? (1–5) > ").strip()
                    if not choice_text.isdigit():
                        print("Numbers only.")
                        continue
                    choice = int(choice_text)
                    if choice < 1 or choice > 5:
                        print("There are five tunnels.")
                        continue
                    if choice == correct:
                        bridge_scene = GAME_MAP.scenes.get("bridge")
                        sigil_here = getattr(bridge_scene, "sigil_on_bridge", None)
                        if sigil_here and getattr(sigil_here, "activated", False):
                            print("You step through into sunlight!")
                            print("Behind you, the sigil detonates in cleansing light.")
                            return "exit"
                        else:
                            print("The ritual wasn't complete. Wraiths swarm you.")
                            return "exit"
                    else:
                        print("The tunnel rejects you; you stumble back.")
                        break
            if picked == "path":
                return "path"

# map: create scenes (make a single DirtPath instance to maintain its wraith state)
class Map:
    def __init__(self, start_scene):
        global GAME_MAP
        self.start_scene = start_scene
        path_scene = DirtPath()
        self.scenes = {
            "death": GameOver(),
            "path": path_scene,
            "rock": RockGarden(),
            "weapons": WeaponsCache(),
            "shrine": ShrineOfEchoes(),
            "bridge": FallenBridge(),
            "cave": FogTunnels(),
        }
        GAME_MAP = self

    def next_scene(self, name):
        return self.scenes.get(name)

    def opening_scene(self):
        return self.next_scene(self.start_scene)

# engine and game loop
class Engine:
    def __init__(self, scene_map):
        self.scene_map = scene_map

    def play(self):
        current_scene = self.scene_map.opening_scene()
        while True:
            current_scene.enter()
            next_scene_key = current_scene.action()

            if next_scene_key == "exit":
                print("\nThanks for playing. Goodbye.")
                break

            if next_scene_key == "restart":
                print("\nRestarting the game...")
                reset_hero()
                self.scene_map = Map("path")
                current_scene = self.scene_map.opening_scene()
                continue

            if not next_scene_key:
                print("\nThe story ends here.")
                break

            next_scene = self.scene_map.next_scene(next_scene_key)
            if not next_scene:
                print(f"\nError: unknown scene '{next_scene_key}'. Exiting.")
                break

            current_scene = next_scene

# start the game
if __name__ == "__main__":
    mymap = Map("path")
    mygame = Engine(mymap)
    mygame.play()
