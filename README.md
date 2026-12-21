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

Rojo only manages these three folders. Anything you build in Workspace in Studio stays yours and is saved in the place file, not in Git.

## Current build: sneak toggle

- Press **C** or **Left Ctrl** (gamepad **B**, touch: the round **Sneak** button) to toggle sneaking.
- Sneaking is half speed, leans the character forward, quiets footsteps, darkens the screen edges and narrows the camera a little.
- The test level (museum gift shop, loading dock, van, street) is built by `src/server/World/TestLevel.luau` from the props in `World/Props.luau` when you press Play. It does not appear in Edit mode.
- In Studio only, a green readout in the top-left shows your speed, for tuning.
- Tuning numbers are in `src/shared/Config.luau`.
