# Heist Crew

A comedy stealth heist game for Roblox. Sneak past dim guards, grab the cheese, escape in the van.

The code lives here and is synced into Roblox Studio with [Rojo](https://rojo.space). Maps and models are built in Studio.

## One-time setup (Mac)

1. **Git**: open Terminal and run `git --version`. If macOS offers to install developer tools, click Install.
2. **Rokit** (installs the right Rojo version for this project):
   ```sh
   curl -sSf https://raw.githubusercontent.com/rojo-rbx/rokit/main/scripts/install.sh | bash
   ```
   Close and reopen Terminal afterwards.
3. **Get the code and the tools**:
   ```sh
   cd ~/Documents
   git clone https://github.com/bingusdingus113/heist-crew.git
   cd heist-crew
   rokit install
   ```
   `rokit install` reads `rokit.toml` and installs Rojo 7.8.1. Your Rojo Studio plugin should be 7.8.x too (the plugin shows its version).

## Every time you work

1. In Terminal:
   ```sh
   cd ~/Documents/heist-crew
   git pull
   rojo serve
   ```
   Leave that window open. It prints `Rojo server listening`.
2. In Roblox Studio, open the Heist Crew place, open the Rojo plugin and click **Connect**.
3. Press **Play** (F5).

When new code is pulled, Rojo updates Studio by itself while it is connected. Press Stop and Play again to test the new code.

## Where things go

| Folder | Ends up in Studio as | What it is |
| --- | --- | --- |
| `src/server` | `ServerScriptService.Server` | Code only the server runs (guards, rules, scoring) |
| `src/client` | `StarterPlayer.StarterPlayerScripts.Client` | Code each player's device runs (controls, HUD, effects) |
| `src/shared` | `ReplicatedStorage.Shared` | Code both use, including `Config` with every tuning number |

Rojo only manages these three folders, plus one setting: it switches `Lighting.Technology` to **Future** so lamps cast real shadows. Anything you build in Workspace in Studio stays yours and is saved in the place file, not in Git.

## Current build: the whole Big Cheese Museum (not interactive yet)

Press Play and the full first heist map is built around you at night. Nothing can be picked up or broken yet; this build is about how the map looks and how the routes fit together.

- **Gift Shop** (west, front): where the dock door leads in. Shelves, counter, claw machine, fuse box, a T-shirt wall, a cheese photo board to stick your face through, a fridge of chilled cheese and a bin of plush Garys.
- **Hall of Cheeses** (the big middle room): colonnade, glass lantern skylight, six exhibits on pedestals, paintings, info desk, chandeliers, the hatch down to the cellar, and the red fire-exit door to the dock.
- **Stinky Room** (behind the gift shop): aging racks, the Ancient Brie under a glass dome, gas masks, and a climbing wall up to its skylight and the roof.
- **Staff wing** (behind the hall): break room, locker room, curator's office, storage, and the **back entrance**: a staff door to the back alley, propped open with a cheese wedge.
- **Laser corridor and Vault** (east): four laser gates, the round vault door (open), the **Grand Gouda** on its plinth under a skylight, deposit boxes and gold cheese.
- **Cellar and Security Room** (under the hall, down the hatch ladder): barrels, old exhibits, the boiler, and the guard's camera monitors with the CAMERAS ON/OFF lever.
- **Outside**: loading dock with the van (you start here), the front plaza with the columned entrance and cheese fountain, the side path, the back alley, the service yard, the street with nine shops, and a rooftop catwalk from the Stinky Room roof to the vault skylight.
- **The guards**: Gary behind the gift shop counter with his sandwich, and his cousins Barry (flashlight, mid-yawn) and Larry (hands behind his back, admiring the Portrait of a Cheddar) in the Hall. They are sculpted, smooth models (see *Sculpted models* below), standing still for now; the guard AI will take their places.
- **The town around it** (scenery you can't reach): rows of houses and flats on every side, the Gouda & Gouder cheese factory with its smoking chimney behind the back alley, a diner, mini mart, laundromat and locksmith on the street corners, roadworks closing the street at both ends (a burst fondue main, and a runaway giant cheese), the Roquefort cinema and the town hall clock tower at the far ends, and a skyline beyond. Invisible walls keep players on the grounds and the street.

How it is built (all of it runs when you press Play; it does not appear in Edit mode):

| File | What it builds |
| --- | --- |
| `World/Museum.luau` | Puts the map together and sets the night lighting |
| `World/Layout.luau` | Every room's size and position, doors and windows. Change the map's shape here |
| `World/Shell.luau` | Walls, floors, ceilings and roofs, with the materials per room |
| `World/Rooms/*.luau` | One file per room with everything inside it |
| `World/Exterior.luau` | Everything outside, including the street, the alley and the roof catwalk |
| `World/Backdrop.luau` | The town around the map, and the invisible walls at its edges |
| `World/Cast.luau` | Places the three guards at their posts (each tagged with a `GuardName` attribute for the guard AI) |
| `World/MeshKit.luau`, `World/Meshes/*.luau` | Builds the sculpted models from the packed meshes in `Meshes/` (generated, don't edit) |
| `World/Props.luau`, `World/ExhibitProps.luau` | Reusable models: van, shelves, crates, pedestals, cheeses, paintings, cameras |
| `World/Build.luau`, `World/Arch.luau` | Helpers for parts and for walls with door and window holes |

## Sculpted models

The guards are not stacks of parts: they are smooth meshes sculpted in code in `tools/sculpt/` (Python) and packed into `src/server/World/Meshes/`. When a server starts, `MeshKit` unpacks each one with Roblox's EditableMesh, bakes it so every player sees it, and shows it as MeshParts. No uploads, no asset ids, no Toolbox models.

- To change a guard, edit `tools/sculpt/guards.py`, then run `python tools/sculpt/build.py` (needs Python 3 and `pip install -r tools/sculpt/requirements.txt`). It rewrites the files in `Meshes/`.
- **Before publishing**: published games block EditableMesh until you turn on **Game Settings > Security > Allow Mesh / Image APIs**. Without it the guards are invisible (Studio playtests work either way).

## Controls so far

- Press **C** or **Left Ctrl** (gamepad **B**, touch: the round **Sneak** button) to toggle sneaking.
- Sneaking is half speed, leans the character forward, quiets footsteps, darkens the screen edges and narrows the camera a little.
- In Studio only, a green readout in the top-left shows your speed, for tuning.
- Tuning numbers are in `src/shared/Config.luau`.
