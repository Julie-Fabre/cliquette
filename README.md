# <img width="50" height="35" alt="image" src="https://github.com/user-attachments/assets/5fc1aa46-d0dd-4e42-9a4e-417871007243"/> cliquette <img width="50" height="35" alt="image" src="https://github.com/user-attachments/assets/90239c84-00cf-4fca-81c9-d5c4c3d6adb2" />


made in grenoble with lots of love, sweat and flux.
currently hibernating.

![](./images/hibernation_time.jpeg)

a fillet brazed steel bike: Rohloff hub, Gates belt, SON dynamo, disc brakes, 700c x 40 mm tyres.

## geometry

adapted & inspired by the Trek Checkpoint SL 5, 54 cm: https://bikeinsights.com/bike-geometries/640d62a8c4a612001b5131e1-2023-trek-bikes-checkpoint-sl-5-54-cm



cliquette numbers are from `bike_final_after_main_triangle_brazing.bcad`. Stack comes out ~8-11 mm higher than the Checkpoint (longer head tube + external lower headset cup) = a Checkpoint with ~10 mm of spacers. So: keep the fork at 405 / 45, zero spacers.

![](./bike_geometry/bike_dims_jig_v2.png)

more drawings in [bike_geometry](./bike_geometry), part docs in [parts_docs](./parts_docs).

## parts

- BB shell: McMaster 89955K601 Easy-to-Weld 4130 Alloy Steel Round Tube, 0.188" Wall Thickness, 2" OD, 1 Foot Long
- Tubing (ZON = Columbus Zona):
    - TT ZONM11560 (ref 104)
    - DT ZONL12670001 (ref 103)
    - ST ZON113640 (ref 78)
    - Seatstays ZON615560 x2 (ref 85)
    - Chainstays ZON114OV425 x2 (ref 79)
    - HT HT2010 (Paragon, for 44 mm cups)
    - Seatclamp ZSC300
- Steerer: Steerer, Steel, Tapered 1-1/8" to 1-1/4", 9" Long × 1 (firsthand framebuilding) = Paragon MS2024, 372 g. Total length 279 mm (measured 20/12): the "9 inch" is the length above the crown race seat. USED for the unicrown fork, see below
- Rear dropouts:
    - right side (drive):
        - Polydrop QR. open up: solves belt opening.
        - Adaptor gates - rohloff beltline
        - Gates sprocket
    - left side (disc):
        - Polydrop
        - OEM2 axle plate (drill a hole on the dropout to hold the oem rather than have monkey bone also because the polydrops i got are not iso). From https://www.rohloff.de/en/service/handbook/oem
- Front dropouts:
    - SON SL Stainless Steel Dropouts - Wide Braze Tab. Product code: 38069 (6 mm thick, 16 mm braze tab, 2 eyelets)
    - SON SL Contact Parts Kit with Cable Exit - 45 degree
- Hubs:
    - rear: 36 hole OEM DB TS Rohloff. O.L.D: 135
    - front: SON 28 SL 6-Bolt Disc Dynamo Hub - 9 x 100mm - Red. Product code: 38808H36. Holes: 36
- Headset: Cane Creek Hellbender 70 Mid-Range Headset - Tapered - ZS44/28.6 | EC44/40 - red
- EBB: PF30-EBB-BLK Eccentric BB for PF30 & 24mm (Shimano) Cranks - Black
- Gates sprockets and crankset:
    - Gates CDX BLACK Rear Sprocket Rohloff - 20T (78980556)
    - Gates CDX Crank Set Direct Mount Rohloff Beltline - 50t (CDXKGA50DMR170)
- Wheel: 700c / 622, 36 hole, 40 mm tyre. Rim Ryde Andra 321 disc, spokes Sapim Race, Rohloff 2-cross, SON 3-cross (details in decisions below)
- tube blocks https://www.thingiverse.com/thing:4557823
- jig bits https://ideas2cycles.com/simple-framebuilding-jig/. more jig ideas: https://theframebuilders.com/bike-jigs/

## good resources

- brazing: https://www.youtube.com/watch?v=OjRMbBl_Tbs, https://www.youtube.com/watch?v=fzI3QHfZPUs, https://www.youtube.com/watch?v=Y2CnJ9lmlQo, brompton: https://www.youtube.com/watch?v=G0zAORVqnaU
- oxy-propane info: https://noviceframebuilder.co.uk/personal-articles/oxy-propane-brazing-update-3/, https://www.bikeforums.net/framebuilders/1187246-propane-flame.html, [oxy acetylene] https://thejimbosliceworkshop.com/temperature-of-oxy-acetylene-flame/
- start-to-finish bike building: https://www.youtube.com/watch?v=iDx8c7Tq4PY&list=PLUJnSFSlakCKcqDTKFwkHSVIxR1PRioMY

## stuff already done (summer 2026)

- 26 - 27/07: Mitered, bored and faced BB from McMaster blank

![](./images/BB_blank.jpeg)

![](./images/BB_centering.jpeg)

![](./images/BB_boring.jpeg)

![](./images/BB_before_after.jpeg)
 [before / after dims]

- 27 - 28/07: Set up jig, practiced brazing icicle (Paul Brodie exercise, first brazing video in good resources)

![](./images/jig_ready_for_setup.jpeg)

- 29/07: Miters: DT-BB, DT-HT (largest butt there per Paul Brodie) yikes - this did not fit! jig setup was wrong in several ways. On to cliquette v3.2; practice brazing ++

![](./images/all_fluxed_up_for_practice.jpeg)

![](./images/DT-BB.jpeg)

![](./images/DT-HT.jpeg)

- 30/07: Practice brazing; Mitered ST-BB, ST notch (DT-BB junction)

![](./images/lil_notch.jpeg)

![](./images/nice_fit.jpeg)

- 31/07: Practice brazing: tube bends before braze snaps - that's good!; NS + brass fillet brazed BB-DT, checked alignment and bent tube back into shape; holes in BB for DT + ST + drain hole (guestimated). Cleaned up flux on DT-BB. Mitered TT-ST and TT-HT - could have used more length on this! large butts. larger butt to HT per Paul Brodie.

![](./images/pratice_brazing_test.jpeg)

![](./images/holey_BB.jpeg)

- 01/08: Filed ST notch to fit with brazing. Holes in HT for TT and DT; NS + brass fillet brazed the main triangle! (tacked in Paul Brodie order: https://www.youtube.com/watch?v=lDHqMyBHAv0, NS all, and then brazed. do over on a section of TT-HT); faced and reamed HT

![](./images/all_jiged_up.jpeg)

- 02/08: Cut to length & mitered and slotted chainstays and added relief cut. Filed dropout inserts down. Cliquette went into hibernation.

![](./images/dropout_inserts_for_filing.jpeg)

![](./images/slotting_chainstays.jpeg)

![](./images/main_triangle_and_chainstays.jpeg)

## to do next

rear triangle:
- [ ] dry-fit, then silver braze the brass guide tubes into the left chainstay (BEFORE brazing the chainstays)
- [ ] hole in seatstays for brazing
- [ ] tack, NS / Brass / Silver braze chainstays
- [ ] Face and ream BB
- [ ] Check + fix alignment
- [ ] Miter seatstays to fit
- [ ] tack, NS / Brass / Silver braze seatstays
- [ ] bridges for seatstays and chainstays to fit, with a bottle boss in each for the mudguards
- [ ] rear disc tab, fitted with the real hub + rotor + caliper

main triangle:
- [ ] guide tubes through the down tube
- [ ] 2 grommet holes in the top tube for the rear light wire (underside, near the head tube + near the seat cluster, within a few cm of the tube ends)
- [ ] bosses: bottle, eyelets
- [ ] ream seat tube, then cut the slot

fork:
- [x] model the unicrown fork: [fork_unicrown.py](./bike_geometry/fork_unicrown.py) (re-run with the 3 measurements below before cutting anything)
- [ ] measure for the model: steerer bottom end to crown race seat step, steerer OD below the seat, SON dropout axle centre to blade tip
- [ ] order: unicrown blades 25.4 x 410, 52/33 crown race BAA0902A-01 (Cane Creek)
- [ ] build a fork fixture (flat plate + dummy axle, holds the blades at the rake angle)
- [ ] build the fork: cut the bends + miter the blades to the steerer, vent holes, guide tube + dynamo wire holes while the blades are loose, fillet braze, crown race seat ring, dropouts, mudguard boss + lamp mount boss, disc tab last

then:
- [ ] build wheels
- [ ] rust protection inside the tubes, paint
- [ ] write up jig setup and chainstay setup here

## shopping status (21/12)

bought:
- [x] levers: Shimano 105 ST-R7020, 2x11 pair
- [x] SON Ladelux headlight + accessories (handlebar switch, charging cable, coaxial connectors)
- [x] internal routing (McMaster): brass guide tube 1/4" OD, 3 ft x 6 + 1 ft x 2 to practice, tube sleeve for hand bending, EPDM grommets (pack of 100), black heat shrink 1/4" ID (pack of 10)
- [x] bosses: bottle bosses, reinforcing stars, eyelet bosses
- [x] Gilles Berthoud mudguards, 700C x 50 mm
- [x] SON rear light, mudguard mount
- [x] fork brake tab x 1: custom laser cut, John Steel, acier brut 5 mm, from fork_tab/fork_tab_custom.dxf (ordered 21/12; asked them to change the quantity to 3)
- [x] spokes + nipples (bike24, ordered 21/12, shipped to France): Sapim Race 2.0/1.8/2.0 black, 264 mm x 38 (rear), 286 mm x 20 (front disc side), 288 mm x 20 (front right side); Sapim Polyax brass nipples 2 mm, black, 14 mm x 80. Check quantities against the order confirmation.

still to buy:
- [ ] fork blades: Columbus unicrown disc 25.4 x 410 ([Framebuilder Supply](https://framebuildersupply.com/products/columbus-unicrown-fork-blades-25-4mm-round-15-5mm-id-tip-1-2-9-wall-length-410), €75.95 the pair + import VAT, no EU seller found). OK to order (light rider only, see the fork section)
- [ ] crown race: Cane Creek 110 52/33 ([Bike24](https://www.bike24.com/p2213747.html), 16,19 €). Find a 1-1/4" (33 mm) crown race cutter first, or someone who has one
- [ ] 2 spare brake tabs: asked John Steel to change the order from 1 to 3; if they cannot, order 2 more
- [ ] housing covers for the entry / exit holes (Framebuilder Supply)
- [ ] Gebla Rohbox + shift cables
- [ ] Gebla ShimKit - A22 or A21, after checking the production year on the levers
- [ ] Hope RX4+ calipers x 2 (mineral oil, red) - after measuring the mount on the left Polydrop insert
- [ ] brake hose (~2 m rear + ~1 m front) + Gebla connection sets with road flange nut x 2
- [ ] rotors, 160 mm: 6-bolt front, Rohloff 4-bolt rear (+ caliper adapter if needed)
- [ ] SON fork crown mount for the lamp, short (37 x 40) - confirm once the Ladelux is measured
- [ ] handlebar (compact drop, 40 cm, 31.8)
- [ ] wheels: 2 x Ryde Andra 321, 36h, 622, disc, black ([bike24](https://www.bike24.com/p2314895.html), €29.99 each on 21/12), rim tape ~22 mm x 2, inner tubes 700x40 Presta x 2 + spare (rim is tube-only, 6.5 mm valve hole), tyres 700x40 x 2. Tick off whatever was in the bike24 order of 21/12.
- [ ] wheelbuilding tools if missing: spoke key, truing stand, dishing gauge, spoke tension meter (Rohloff min 1000 N, rim max 1400 N)
- [ ] rust protection spray + straws, paint

still to finalize:
- [ ] fork: measurements + checks listed in the fork section
- [ ] rear caliper mount: measure the Polydrop hole spacing (~34 mm = flat mount, ~74 mm = post mount)
- [ ] front caliper: post mount on the IS tab with an adapter, or flat mount to match the rear
- [ ] ShimKit version: production year of the levers (2022 onwards = A22, older = A21)
- [ ] hose type: check what the Hope caliper fittings take
- [ ] enough coaxial connector sets? 2 needed (crown + front of top tube), optional 3rd at the seatstay bridge
- [ ] tyres: which 700x40
- [ ] badge, name plate, paintjob

## decisions

routing (all internal, brass guide tubes 1/4" silver brazed 56 %, full-length housing / hose inside):
- 2 Rohloff shift cables + rear brake: down tube -> out just before the BB (~10 cm exposed under it, the EBB fills the shell) -> left chainstay. Fit the chainstay guide tubes BEFORE brazing the chainstays, dry-fit first.
- front brake: inside the left fork blade, holes on the inner / outer face (not front / back)
- dynamo front: wire inside the right fork blade (SL contact), out near the top of the blade
- rear light: through the TOP tube, no guide tube, grommets on the underside near the head tube and near the seat cluster -> seatstay bridge -> along the mudguard. Leave a loop at the lamp so the fork turns fully.
- Ladelux switch + charging cables stay external, along the front brake hose, under the bar tape

bosses (stainless, silver brazed, 1/4" drill): 3 bottle cages (DT top, ST, under DT) + 1 in each bridge + mudguard mount on the fork; reinforcing stars; M5 eyelets at the dropouts for the mudguard stays. No rack.

brakes: disc, 160 rotors, front 6-bolt (SON), rear Rohloff 4-bolt. Front IS tab on the left blade (see fork). Rear mount is on the left Polydrop insert. Fit tabs with the real hub + rotor + caliper in place.

lights:
- SON Ladelux, standing mount (not upside down), SON short crown mount. Handlebar switch 40 cm cable, charging cable 46 cm.
- coaxial connector sets: 1 at the crown (lamp wire to the wire from the right blade), 1 at the front of the top tube for the rear light, optional 3rd at the seatstay bridge
- rear light: SON, mudguard mount, wide version. Its cable is 1.9 m, ~1.6 m needed: thread it through the top tube first, measure on the frame, then cut and solder the connector at the front.

mudguards: Berthoud 700C x 50. Bridges + fork mount all 15-20 mm above the tyre (tyre radius ~351). Check 50 mm fits between the chainstays, dimple if tight. Front stay bends around the caliper.

seat tube: ream to 27.2 after all brazing, before cutting the slot. File the top square.

## fork (unicrown, straight blades, no crown)

long notes (all sections, dropped options, the numbers behind this): [fork_tab/fork_notes_full_21-12.md](fork_tab/fork_notes_full_21-12.md)

parts:
- blades: Columbus unicrown disc, 25.4 round x 410, 1.2/.9 (to order, see shopping status)
- steerer: Paragon MS2024 tapered 1-1/8 -> 1-1/4, 279 mm total (have it)
- dropouts: SON SL stainless, 6 mm, 16 mm tab slotted into the blade tip
- headset: Cane Creek Hellbender, keep it, swap the crown race for the 110-Series 52/33 (BAA0902A-01)
- brake tab: custom laser cut, [fork_tab/fork_tab_custom.dxf](fork_tab/fork_tab_custom.dxf), paper template [fork_tab_custom.pdf](fork_tab/fork_tab_custom.pdf) (print at 100 %)

cut list (model 21/12):
- cut 38 mm off each blade tip (tip OD 20, the 16 mm SON tab fits). Leg 292 mm from tip to start of bend.
- cut the bend at 66 of its 90 degrees, miter to the steerer. Blade joint sits 4 to 32 mm below the crown race seat.
- trim the steerer bottom to 35 mm below the seat (15.6 mm off). 41 mm spare on top.
- blades 6.63 degrees to the steerer (side view) = 45 mm rake. Legs lean OUT 2 degrees +-0.5 (front view) = +-2.5 mm at the top of the leg: less and the rotor touches the left blade, more and the tab hangs off the blade.
- vent holes from each blade into the steerer.
- after brazing: cut the crown race seat from 33.68 to 33.0 mm (needs a 1-1/4" cutter, find one).

brake tab:
- mild steel 5 mm, 100 x 43 mm, 2 holes 6.2 at 51.0. Sits on the back of the LEFT blade, 26 to 125 mm up from the axle, pointed end up. Caliper on the wheel-side face, 4 mm inboard of the dropout's inner face.
- cut 4 mm oversize: file the long edge to the blade, ~4 mm off on the wheel-side face, 7-9 mm on the outer face (bevel). Remove the mill scale first. Fit it with the real hub + rotor + caliper in place.
- SILVER braze it, not brass (keeps the blade strong where the stress is highest).

lamp + mudguard (no crown):
- lamp: M6 hole front to back through the steerer, 18 mm below the crown race seat, flat boss on the front. SON short crown mount (37 x 40).
- mudguard: disc plug brazed into the steerer end, M5 in the middle, ~5 mm spacer, hole in the mudguard ~7 degrees behind the top of the wheel.

measure before cutting, then re-run bike_geometry/fork_unicrown.py:
- [ ] steerer: bottom end to crown race seat step (assumed 50.8), OD below the seat (assumed 38.1), wall (assumed 1.6)
- [ ] SON dropout: axle centre to where the blade tip ends (assumed 23)
- [ ] Ladelux body size (assumed 54 dia x 60)
- [ ] shoe: front of shoe ahead of the pedal axle and out from the centreline (assumed 100 / 100)

check on the real parts (no model settles these):
- [ ] rotor to left blade (2.2 mm in the model), before brazing the dropouts
- [ ] caliper to spokes (-1 +-3 mm in the model), on the built wheel, before brazing the tab. Way out: 180 rotor.
- [ ] toe to mudguard (-1.6 mm in the model)

fit + strength in short: nothing collides (tightest: mudguard to steerer end 3.7 mm, rotor to left blade 2.2 mm). At 75 kg all-in the tab is fine in mild steel and the left blade has a factor ~1.8 in a hard stop (1.1 next to a brass braze, hence silver). The left blade is light for a disc: this fork is for a light rider, it would probably not pass the ISO brake test.

models: bike_geometry/fork_unicrown.py (report, drawing, DXF; run inside FreeCAD for 3D), fork_tab_strength.py, fork_unicrown.slvs (SolveSpace, written by fork_unicrown_slvs.py).

## brakes, shifting, handlebars

- levers: Shimano 105 ST-R7020 2x11 (have them). Fallback GRX ST-RX600.
- [Gebla Rohbox](https://www.sjscycles.co.uk/hub-spares/gebla-rohbox-shiftbox-black44988/) (£194.99) + standard Shimano road shift cables and housing
- Gebla ShimKit: [A22](https://www.sjscycles.co.uk/hub-spares/gebla-rohbox-shimkit-a22-for-shimano-grx810-grx600-grx400-105-str7020/) (£149.99) for levers made 2022 onwards, A21 for older. Check the production year on the levers BEFORE ordering.
- calipers: Hope RX4+, mineral oil (not DOT), red. Do not order yet:
    - rear: measure the hole spacing on the left Polydrop insert. ~34 mm = flat mount caliper, ~74 mm = post mount caliper.
    - front: post mount on the IS tab with an adapter, or flat mount to match the rear
    - shops: [r2-bike](https://r2-bike.com/HOPE-Caliper-RX4-Postmount-for-Shimano-Campagnolo-Mineral-Oil-red), [Westbrook](https://www.westbrookcycles.co.uk/rx4__complete_post_mount_disc_brake_caliper-5641) (£90), Gebla (119 €)
- hose: 5 mm Shimano SM-BH90 type, ~2 m rear + ~1 m front. Check what the Hope fittings take first.
- lever end of each hose: Gebla connection set with the ROAD flange nut x 2 (the MTB nut destroys the lever thread)
- handlebar: compact drop (reach 70-80, drop 115-125), slight flare, 31.8, 40 cm centre-to-centre at the hoods

## wheels

[wheels/spoke_calc.py](./wheels/spoke_calc.py)
- rims: Ryde Andra 321, 36h, 622, disc, front and rear. Tube-only, max spoke tension 1400 N.
- spokes: Sapim Race 2.0/1.8/2.0, brass nipples (ordered)
    - rear Rohloff, 2-cross (never 3): 264 mm both sides
    - front SON, 3-cross: 286 mm disc side (left), 288 mm right. Keep them apart.
- ERD not measured (Ryde 600, SON calculator 601): measure the rim before lacing
- Rohloff: check a black support ring sits on each flange BEFORE lacing. Leading spokes heads in, trailing heads out. Min tension 1000 N.
- check caliper to spokes on the built front wheel. Way out: 180 rotor.

## to figure out

- badge, name plate, paintjob
- rust protection inside the tubes: spray can + [long straws](https://www.amazon.com/Replacement-Straws-Flexible-Plastic-Extension/dp/B09K3T496C?th=1), [video](https://www.youtube.com/watch?v=3Yi6cjuqVHA)

## painting inspo

https://www.behance.net/gallery/28363453/THE-BIKE-PROJECT , https://www.flickr.com/photos/54067629@N02/5062963141/in/photostream/, https://www.designboom.com/design/festka-bespoke-porcelain-spectre-model-12-18-2019/
