# Original scene routes: first C5 entry versus ABC return

## Result

The preserved original scripts establish a concrete ordering difference: the ordinary post-intro `GoBack` handler calls `updateStage` **after** selecting the room palette; the ABC `LearnReturn` handler does not. Both subsequently invoke the common location reconstruction, which selects PalC5 before assigning LocC5 to sprite4. This is a targeted compatibility hypothesis, **not proof that adding a redraw fixes Wine**. No game/script bytes, native reference files or runtime modules were changed.

## Provenance / retained export

Read-only reference root: `/home/test/magnus-myggen-leg-og-laer-reimplementation`.
Starting reference: `docs/e3-background.md:7`; C5-specific evidence: `assets/c5-room-01/evidence.json`.
New reproducible export in launcher tree: `local/runtime/mm1-scene-return-reference/scene-paths.json` via `extras/retain_scene_return.py`.

Original source identities:
- MAGNUS.EXE: `f105696d890ed31d2c841906fa6d5314d815c637672dbe7ceeb2d6b7433b31d5`.
- MMB09.DXR: `0def8d818bd5a753d6014c8222071c7356144f12472d6fb8c377dd342b814a37`.
- MAGNUS0.DXR: `95e08aed02373f59ab930832867e77eb02f57b8c8e831497632c1d40f089da4d`.

Used retained read-only `director_probe.py` / `retain_drop_evidence.collect()` for projector scripts/casts. The generic DXR layout in `clock_director_probe.load` was reused in memory with each explicit source digest. MMB09 contains an undefined CP1252 byte in an alphabet display constant: strict decoding failed. The isolated loader preserves it with surrogateescape; no replacement letter or character semantics inferred. No native-tool file modification or __pycache__ writes. Export is static bytecode, not observed original execution.

## First room after natural intro

MAGNUS0.DXR RID21 `exitFrame`, `0x604..0x60c`, calls `go("GoBack","magnus")` at0x60a.

Projector VWLB RID558 contains `GoBack` at frame43 and `LearnReturn` at frame48. Replayed VWSC RID12 delta records show frame43 main script word0x05e3 (cast1507), frame48 word0x0569 (cast1385). Cast joins:
- cast1507 / CASt4475 → Lctx967 → Lscr4740.
- cast1385 / CASt1445 `LearnReturnScript` → Lctx944 → Lscr3833.
These are retained score/cast assignments, not dynamic invocation traces.

RID4740 `enterFrame`, 0x12bd3d:
1. HideAllSprites.
2. updateStage at0x12bd44.
3. puppetPalette("Pal"+gCurrentLoc) at0x12bd51.
4. **updateStage at0x12bd56.**

RID4740 `exitFrame`, 0x12bd61, restores hooks/puppets, clears sprites, assigns sprite4 Darkness, requests transition9, restores pocket-help/sound state, then GoLocation(gCurrentLoc) at0x12bdb4 and ChangeLocation(gCurrentLoc,gCurrentLoc) at0x12bdbd. Projector initialization sets gCurrentLoc=C5 at0x126243 before its intro movie; saved-state loading can alter initial location, so this is the fresh-C5 route, not every saved game.

## ABC route and return

C5 location script RID1353 NewLocation binds HSC5ABC on sprite30 with rectangle(383,53,35,90) at0x12c7c4. CASt4176 `HSC5ABC` → Lctx830 → Lscr1886.

RID1886 `mouseUp`,0x103f17:
StopC5Story → HideAllSprites → clear actorList → updateStage at0x103f29 → go(1,"MMB09") at0x103f31 → puppetTransition(9).

MMB09 RID297 `GlobalKeyUp`,0xb81e, tests keyCode53 and not gVideoPlaying. On that route:
HideAllSprites → updateStage at0xb832 → go("LearnReturn","Magnus") at0xb83a.
Book-button RID329 mouseUp uses the same return target when no video is playing. `stopMovie` RID313 only restores searchPath in its retained body.

Projector RID3833 `enterFrame`,0x1258bb:
1. HideAllSprites.
2. updateStage at0x1258c2.
3. puppetPalette("PalC5") at0x1258c8.
4. **Return, without another updateStage in this handler.**

RID3833 `exitFrame`,0x1258d1:
SetGameHooks → SetSpritePuppets(1) → ClearAllSprites → InitSoundMeter → InitSprite(4,"Darkness",0,0,0) → puppetTransition(9) → GoLocation(C5) → ChangeLocation(C5,C5) at0x12590a → go("GameLoop").

Thus ABC uses a special movie-return wrapper, but it does NOT bypass the shared NewLocation reconstruction. The wrapper's explicit post-palette stage-update differs from initial GoBack. Whether the Director scheduler already updates between these callbacks remains unmeasured; absence of the explicit call alone does not establish missing realization.

## Shared C5 reconstruction and Entering

ChangeLocation RID3601 at0x12888f calls local function0=broadcast with `(MM,NewLocation,old,new)`.
`broadcast` at0x128737 calls GlobalEvent first, then the current location Event and then registered location objects, gated by returns.

GlobalEvent RID4872 NewLocation:
- sends Leaving, writes gCurrentLoc, dispatches previous location Leaving;
- selects LocScript+C5, dispatches **Entering** at0x127ca9;
- resets gLocationList;
- puppetPalette("PalC5") at0x127cbe;
- **InitSprite(4,"LocC5",0,0)** at0x127cd0;
- old-location UnloadItem only when old!=new (not C5→C5);
- ClearAllSprites, pocket Rebuild.

C5 RID1353 **Entering**,0x12c82a..0x12c858, contains LoadItem(DlgMM69) and LoadAnimation for MMSpkL/MMSpkR/MYFlyR. It has no explicit InitSprite, SetSpriteCast or updateStage in that branch. It therefore supplies no evidence for the proposed direct background paint before palette selection. Internal effects of the called loaders are not inferred.

C5 **NewLocation**,0x12c64b, builds actors/props/hotspots and LocC5F on sprite10, and calls updateStage at0x12c81c, after the common background assignment. Do not conflate Entering and NewLocation.

InitSprite RID3989 at0x106a53 calls SetSpriteCast (0x106569) and SetSpriteLoc (0x10662d), then sets visibility; sprite4 is reassigned, not merely unhidden with its old member untouched. ClearAllSprites at0x106ac7 treats sprite4 separately and clears subsequent channels; it does not contain a second background-member assignment. C5→C5 skips UnloadItem, so member-level reuse is possible; actual decoded/RGB-cache reuse remains unknown.

## Actual background identity

LocC5 is cast334 / CASt466, KEY entry230 → BITD804 at5716333,223715 bytes, SHA256 `7073cea503fc3d04f1c3da23f4fd85cd4efabd4e7fe8e36675e18e4de6261ce6`.
It is **641x425, pitch642, 8bpp, rect(-7,0,418,641)**, registration(0,0), palette member841. That member is PalC5 / CASt89 (CAS zero-based840). This is not the previous sampled640x480 all-zero transition DIB. Any further upload observation must bind these original indexed pixels or a documented compositor-derived region, not dimensions alone.

## Repair decision / current limits

The known live trace still proves wrong room pixels after ABC and a late C5 update, but did not observe these script calls. Static order and GDI wall times are separate evidence. The concrete suspect is the return wrapper's palette-to-stage/transition boundary, possibly combined with retained member data, not a missing C5 NewLocation assignment.

No supported external API has been established to invoke the Director `updateStage` boundary at the required point. Sending WM_PALETTE/RedrawWindow already failed; repeating it would not test this script distinction. Editing LearnReturn bytecode to add updateStage would violate the no-game-patch boundary. Therefore no candidate fix or new live run was performed in this static milestone, and no new AppImage was built. A justified runtime correction still needs a source-backed Director/Wine rendering boundary tied to this ordering, or an explicitly supported engine option; the preserved scripts alone do not provide such a switch.

No processes started except synchronous read-only parsing. No VM, save, native assets/code, original AppImage, staged index, or host display changed. Staged digest rechecked unchanged; disk7.1GiB free. No commit/push.
