# Opponent Algorithm

## 1. Problem
<!-- What the AI must decide every frame and with which information -->

## 2. Data used
<!-- Ball state (x, y, vx, vy, speed), paddle centers, constants from config.py -->

## 3. Trajectory prediction (`simulate_flight`)
<!-- Pseudocode + why it uses the same step and bounce rule as Game -->

## 4. Candidate search with pruning (`choose_paddle_target`)
<!-- Pseudocode: the 9 hit zones, prune 1 (court), prune 2 (time), return simulation, best key -->

## 5. Decision and difficulty (`BacktrackingBot.decide`)
<!-- React distance, fixed error per approach, speed_factor, presets table -->

## 6. Complexity
<!-- Time and space, with the real numbers of this project -->

## 7. Limitations and future work
<!-- e.g. depth 1 only, no recursion yet, recalculated every frame -->