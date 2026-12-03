# Third-party assets

Thanks to everyone below. All assets are free; licences are listed per source.
Files were trimmed (unused files left out, textures downscaled) but are otherwise unchanged
unless noted.

## Quaternius (https://quaternius.com), CC0 1.0

- `cardkit/`: "3D Card Kit - Fantasy" (Standard), https://quaternius.itch.io/3d-card-kit-fantasy
  (see `cardkit/LICENSE.txt`). Twenty-nine spell card pictures are rendered from its card scenes.
- `monsters/` (`blob/Cat.gltf`): the room's cat, from the "Ultimate Monsters" pack.
- `buildings/`: "Ultimate Fantasy RTS" pack (files renamed to card ids).
- `nature/`: "Stylized Nature MegaKit" (Standard), https://quaternius.com/packs/stylizednaturemegakit.html,
  downloaded from the OpenGameArt mirror https://opengameart.org/content/stylized-nature-megakit.
  Normal maps dropped and textures downscaled to 512 px.

## Kenney (https://kenney.nl), CC0 1.0

- `candy/`: "Food Kit" (lollypop, cupcake, donut-sprinkles, ice-cream, popsicle, candy-bar,
  cookie-chocolate, sundae + `Textures/colormap.png`), from the OpenGameArt mirror
  https://opengameart.org/content/food-kit.
- `fx/` (`fx/particles/`): "Particle Pack", from the OpenGameArt mirror
  https://opengameart.org/content/particle-pack-80-sprites. Downscaled to 128 px and
  converted to white with brightness as alpha.

## Sound and music, CC0 1.0

- `audio/` (`audio/sfx/`), by **Kenney**: "Interface Sounds" (https://opengameart.org/content/interface-sounds),
  "50 RPG sound effects" (https://opengameart.org/content/50-rpg-sound-effects),
  "54 casino sound effects" (https://opengameart.org/content/54-casino-sound-effects-cards-dice-chips),
  "85 short music jingles" (https://opengameart.org/content/85-short-music-jingles).
- `audio/sfx/`, by **rubberduck**: "75 CC0 breaking / falling / hit sfx"
  (https://opengameart.org/content/75-cc0-breaking-falling-hit-sfx).
- `audio/music/menu.mp3`: "Happy Clappy Loop" by **OwlishMedia** (https://opengameart.org/content/happy-clappy-loop).
- `audio/music/match.mp3`: "Happy Adventure (Loop)" by **TinyWorlds** (https://opengameart.org/content/happy-adventure-loop).
- Files were renamed to `<sound set>_<n>.ogg`; the mapping lives in `autoload/audio.gd`.

## Kay Lousberg, KayKit (https://www.kaylousberg.com), CC0 1.0

- `heroes/`: "KayKit Character Pack: Adventurers" 1.0 (Mage, Barbarian),
  https://github.com/KayKit-Game-Assets/KayKit-Character-Pack-Adventures-1.0 (see `heroes/LICENSE.txt`).
- `room/`: "KayKit Furniture Bits" 1.0 (table, chair, armchair, couch, cabinet, shelf, lamp, picture
  frames, rug, cactus, books), https://github.com/KayKit-Game-Assets/KayKit-Furniture-Bits-1.0, and
  "KayKit Restaurant Bits" 1.0 (kitchen counters, wall cabinet, stove, bowl, plate, door),
  https://github.com/KayKit-Game-Assets/KayKit-Restaurant-Bits-1.0. Both CC0 1.0.

## game-icons.net (https://game-icons.net), CC BY 3.0

Licence: https://creativecommons.org/licenses/by/3.0/ . Source: https://github.com/game-icons/icons .
Change: the black background square was removed so the icons are white on transparent.

- `icons/`, by **Lorc** (https://lorcblog.blogspot.com): fireball, burning-meteor, pollen-dust,
  sprout, wrapped-sweet, snowflake-2, crossed-swords, cut-diamond, checked-shield, sword-break,
  star-swirl, snowing, spiral-shell, volcano, flame-claws, heat-haze, guillotine, burning-book, root-tip,
  leaf-swirl, thorny-vine, wolf-howl, back-forth, stiletto, punch, lightning-frequency, shattered-glass,
  frozen-orb, ice-bolt, snowman, bubbles, sprint, dripping-goo, heart-drop, crossed-slashes, hood,
  angel-wings, spark-spirit, shield-reflect, mirror-mirror, sun-radiations, acorn, scroll-unfurled, match-tip,
  crystal-ball, ice-shield, sundial, stone-tower, ice-cube, stone-block, sunbeams,
  evil-moon, spotted-mushroom, death-zone, burst-blob, flame-tunnel, flaming-arrow, power-lightning, ember-shot,
  burning-embers, tooth, ice-spear, snowflake-1, frozen-block, crown-coin, cursed-star, screaming, bubbling-flask,
  crown, haunting.
- `icons/`, by **Delapouite** (https://delapouite.com): card-exchange, falling-rocks, chimney,
  mushrooms-cluster, spiral-lollipop, sandstorm, present, anticlockwise-rotation, clockwise-rotation,
  carnivorous-plant, sickle, grave-flowers, dog-house, cupcake, cookie, candy-canes, party-popper, jelly-beans,
  ice-spell-cast, igloo, two-coins, coins, robber, desert-camp, shop, dream-catcher, musical-notes, falling-star,
  well, guards.
- `icons/`, by **Sbed**: lava. By **Caro Asercion**: toothbrush.
- `icons/`, by **Willdabeast** (https://wjbstories.blogspot.com): round-shield.
- `icons/`, by **Sbed** (https://opengameart.org/content/95-game-icons): health-increase.
- `icons/`, by **Zeromancer**: heart-plus.

## Fonts

- `fonts/`: "Lilita One" by Juan Montoreano, SIL Open Font License 1.1 (see `fonts/OFL.txt`),
  https://fonts.google.com/specimen/Lilita+One .

## Project art

- `icons/heart.svg`, `icons/sparkle.svg`: simple shapes drawn for this game.

- `card_backs/`: card back designs made for this game by the project owner (backs_v4 set: Ember Reign,
  Frostbound, Verdant Bloom, Candy Realm), resized to 256x358. `card_backs/dunes.png` is Frostbound recoloured to sand gold
  (tools/make_dunes_back.gd).
- `monsters/forged/`: every creature, modelled, rigged and animated for this game in Blender. Mycelia
  (`mycelia_spore_weaver.glb`, source `art_src/Mycelia.blend`) was made by hand; the rest are built by the
  recipes in `art_src/forge/creatures/` (run them in Blender, see `art_src/forge/core.py`).

- Dressed creatures in `monsters/forged/` (Dune Raptor, Emberkit, Sand Fox, Taffy Wolf Matron, Snow Wolf,
  Carrion Hound, Shiba Shepherd, Oasis Alpaca, Bog Toad) start from Quaternius's animated animals
  (Velociraptor, Fox, Wolf, Shiba Inu, Alpaca, Frog; CC0, https://quaternius.com, via https://poly.pizza),
  recoloured and given card props in Blender (`art_src/forge/dress.py`, sources in `art_src/models/`).
## Sketchfab (https://sketchfab.com), CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/) or CC0

- `monsters/sf/<card id>.glb`: creature models by the authors below, used for the named cards.
  Changed: decimated, textures downscaled and glow maps baked into the colour map, normal/PBR maps
  dropped, props and base plates removed, missing Idle/Walk/Attack/Hit/Death clips added
  (see `art_src/sketchfab/`). Fire and Ice Elemental is split into its two figures.

- "A Rhino beetle" by aaadragon, https://sketchfab.com/3d-models/a-rhino-beetle-83b3e7f2c3d84678a06d68d360efac50 (`sun_scarab`)
- "Alpaca" by kenchoo, https://sketchfab.com/3d-models/alpaca-a81fdf43bbec4d7baae161cb63a11823 (`oasis_alpaca`)
- "Animated Chipmunk" by igor-lir, https://sketchfab.com/3d-models/animated-chipmunk-209cfae5e4c647df8fca2691647229ff (`sugar_hoarder`)
- "Animated Dog, Shiba Inu" by quander, https://sketchfab.com/3d-models/animated-dog-shiba-inu-9abfce885a834399b2c3ccaed51cd474 (`shiba_shepherd`)
- "Animated Dragon Runs Slow Motion Loop" by LasquetiSpice, https://sketchfab.com/3d-models/animated-dragon-runs-slow-motion-loop-840128a1f87a41698464a135627797df (`ignis_ember_storm`)
- "Animated Dragon Three Motion Loops" by LasquetiSpice, https://sketchfab.com/3d-models/animated-dragon-three-motion-loops-eca98cf6cd084c1596cecf716e110c29 (`dusk_wasp`)
- "Animated Flying Fluttering Butterfly Loop" by LasquetiSpice, https://sketchfab.com/3d-models/animated-flying-fluttering-butterfly-loop-80f8d9a6dadc411e89ca366cb0cfb0d9 (`glowmoth`)
- "Animated Tyrannosaurus Rex Dinosaur Running Loop" by LasquetiSpice, https://sketchfab.com/3d-models/animated-tyrannosaurus-rex-dinosaur-running-loop-38007d947ae74dea83988cb0b08ee053 (`dune_raptor`)
- "Arachne Animated - MythCreature Round 3" by Giru, https://sketchfab.com/3d-models/arachne-animated-mythcreature-round-3-8963cd6dedec41e7817a5cc22f7793c5 (`nocturna_velvet_queen`)
- "Armored King" by Calviking073, https://sketchfab.com/3d-models/armored-king-e3978fb660cf47278485d44eeba488ef (`grand_fence`)
- "BabyShroom" by DreamsOfDecay, https://sketchfab.com/3d-models/babyshroom-281fe82f39f945bc89e9b57414b1df03 (`puffcap`)
- "Basical_snail" by kenchoo, https://sketchfab.com/3d-models/basical-snail-6f0127a9cd314d9aaa3ae93dab1aaf3d (`taffy_snail`)
- "Behemot Cat" by alexandra.m.neville, https://sketchfab.com/3d-models/behemot-cat-f7bc7fac947548c8a99836f9edbf5755 (`bonbon_behemoth`)
- "Black Ox Beetle" by ThatMelGuy, https://sketchfab.com/3d-models/black-ox-beetle-77257801e7d84521b61d84d18ba90076 (`barkbeetle`)
- "black panther" by kenchoo, https://sketchfab.com/3d-models/black-panther-7fca11c89cca4362a525c891a8345112 (`moonlit_stalker`)
- "Blob Monster" by alexalbinyana, https://sketchfab.com/3d-models/blob-monster-cea04aa089c14983b5896f8785771b7c (`jellywobble`)
- "Blood Demon Prince" by Vasian-Digital3D, https://sketchfab.com/3d-models/blood-demon-prince-6a6751b7651443119fecc7f18ce2819e (`cinder_fiend`)
- "Blue Husky" by Smafams, https://sketchfab.com/3d-models/blue-husky-a993f1f540714596a1b25bb37bbaeea6 (`snow_pup`)
- "Bone Dragon" by shenmi, https://sketchfab.com/3d-models/bone-dragon-d929dc74d3ed42b6a2d958011f83dc6a (`dune_leviathan`)
- "Brachiosaurus altithorax" by DanielWalsh, https://sketchfab.com/3d-models/brachiosaurus-altithorax-c987f8cbfb7a4657af49eaa0998addec (`ancient_hollowneck`)
- "Calibur | VGDC" by MooKorea, https://sketchfab.com/3d-models/calibur-vgdc-c2957286fc254cfbb4d2fb4253c595cb (`herald_of_the_sleeper`)
- "Camel" by eb78, https://sketchfab.com/3d-models/camel-99af7daa5baf450ea7b809937937e6d5 (`caravan_master`)
- "Cerberus" by SeducedPigeon (Sian Knight), https://sketchfab.com/3d-models/cerberus-2e3c41e089f64f82afbcfcd64ff3bdb8 (`twinflame_hound`)
- "Character Free Golem Rock By Oscar Creativo" by OSCAR CREATIVO, https://sketchfab.com/3d-models/character-free-golem-rock-by-oscar-creativo-9383d3630e2945c5bdac5f7063308037 (`molten_titan`)
- "Cloud Lion" by Rasamimanana Cyril, https://sketchfab.com/3d-models/cloud-lion-5d5b2a197c664856ad17d813934d2c15 (`cotton_puff`)
- "Cragle" by ChamberSu, https://sketchfab.com/3d-models/cragle-595defc6c81e40ddbca435b78e0ae9f7 (`frostfang`)
- "Crystal deer" by Coffeek, https://sketchfab.com/3d-models/crystal-deer-99ca940c1f574ea19b7d314f4a743fa7 (`iceling`)
- "Cursed Undead Soldier Rig" by DM-913, https://sketchfab.com/3d-models/cursed-undead-soldier-rig-b2e39de76b834d978adee5716aec814d (`bloodbow_ranger`)
- "Dancing Crab - Uca Mjoebergi" by Bohdan Lvov, https://sketchfab.com/3d-models/dancing-crab-uca-mjoebergi-280863886fee409ab3c8168f07caa89f (`sand_scuttler`)
- "Demon" by Daisy.Swart, https://sketchfab.com/3d-models/demon-57a7a026d3ab42988d098be9103af7f2 (`vexa_grudgekeeper`)
- "Dragon" by rayleighsyafiq, https://sketchfab.com/3d-models/dragon-3e2e1aea18dc4a7da30b500ed9580b72 (`inferno_drake`)
- "Dragon flying" by NORBERTO-3D, https://sketchfab.com/3d-models/dragon-flying-78f809b98bbe426e94d4024dc894b206 (`ember_wyrmling`)
- "Drugdör The Golem Animated" by Phons, https://sketchfab.com/3d-models/drugdor-the-golem-animated-19c1855bdb2c4cdc89da2cfb64da48cf (`glacier_tortoise`)
- "European Dragon" by Regina Cachoa, https://sketchfab.com/3d-models/european-dragon-82f393a2e6c048ad80c171ce3b3a7b87 (`sleeper_beneath`)
- "Fennec Fox" by Mr. Bird, https://sketchfab.com/3d-models/fennec-fox-c2b49407c2864402af1f27a338efcf49 (`sand_fox`)
- "Fire and Ice Elemental" by Matthias Degroote, https://sketchfab.com/3d-models/fire-and-ice-elemental-63bb209abd70430dad8c2bab5caee9a3 (`flame_tiki`, `glacial_wisp`)
- "Forest Guardian" by Jessie, https://sketchfab.com/3d-models/forest-guardian-0c07eb6b4be641f0975d2d1a80451cf8 (`moss_oracle`)
- "Ghost Stag" by HenryBoadle, https://sketchfab.com/3d-models/ghost-stag-2ce5ec0844114576a247b1de2011e0c7 (`sandwraith`)
- "Goblin Animations" by codywellman, https://sketchfab.com/3d-models/goblin-animations-b9705b05dd6c47b29ec943bc096cbf3a (`sand_pickpocket`)
- "Goblin Ghoul" by Rodrigo Bento, https://sketchfab.com/3d-models/goblin-ghoul-a6c6fffee3d34823b6d87a7054782577 (`sugar_smuggler`)
- "Great White Shark" by Mateus Schwaab, https://sketchfab.com/3d-models/great-white-shark-e4f107a6d87b424fb165aba9a53d0665 (`glacier_shark`)
- "Hell Hound" by Mateus Schwaab, https://sketchfab.com/3d-models/hell-hound-23cc6fa23e6b41f49f3467986ca1e61e (`cinderpup`)
- "Hell Monster" by Abimael Gonzalez, https://sketchfab.com/3d-models/hell-monster-b3cbec1332294a5f8d90754f8b8f18df (`magma_wraith`)
- "Ice golem" by CyberDriger83, https://sketchfab.com/3d-models/ice-golem-4070bce587134fe99c99df46d7b44c3a (`blizzard_titan`)
- "Idle animation Golem" by Di Co, https://sketchfab.com/3d-models/idle-animation-golem-d897a9c635304bd986c3e84d85bad268 (`mossback_colossus`)
- "Jellyfish_003" by n-, https://sketchfab.com/3d-models/jellyfish-003-7ef761c3eb2143b6a7178ddfb97e9e88 (`spore_drifter`)
- "Kaiju : Toad" by Jean_Guzda, https://sketchfab.com/3d-models/kaiju-toad-3cc5fe7b9ee34d448b16e04985a0cdf2 (`grave_toad`)
- "Kalestra the Sorceress" by Alena, https://sketchfab.com/3d-models/kalestra-the-sorceress-87637fba3f7c41d2bf23df2987185102 (`ice_sage`)
- "Koi Fish" by 7PLUS, https://sketchfab.com/3d-models/koi-fish-236859b809984f52b70c94fd040b9c59 (`moon_guppy`)
- "Leonine Hydra" by Spinnee, https://sketchfab.com/3d-models/leonine-hydra-ed8960cc0e29410588d9663b38375af8 (`snowfang_alpha`)
- "Lich" by Spinnee, https://sketchfab.com/3d-models/lich-4ad4ece50273473ba1d843797b8f4fa6 (`glacial_archmage`)
- "Lizardman" by DJMaesen, https://sketchfab.com/3d-models/lizardman-a710eb3eaeab4200a2ff83abc9b0c4db (`dune_bandit`)
- "Low poly fox by PixelMannen (Animated)" by tomkranis, https://sketchfab.com/3d-models/low-poly-fox-by-pixelmannen-animated-371dea88d7e04a76af5763f2a36866bc (`emberkit`)
- "Low-poly orc" by Riltariki, https://sketchfab.com/3d-models/low-poly-orc-62f1637181cb4f6aa38897f5b7ab5edf (`magma_chieftain`)
- "Lowpoly Firefly" by Caledhril, https://sketchfab.com/3d-models/lowpoly-firefly-5effa6605b5545f2915da8b8fff8fa48 (`cinder_wisp`)
- "Meerkat (Smoothie-3D upload)" by Thomas Flynn, https://sketchfab.com/3d-models/meerkat-smoothie-3d-upload-fca66ca156f148a9a169843c357f6821 (`meerkeep`)
- "Model 53A - Flatback Sea Turtle" by DigitalLife3D, https://sketchfab.com/3d-models/model-53a-flatback-sea-turtle-442372b7f02b4730882d41d959726156 (`mossback`)
- "Mothman Rig" by NO DONT EAT ME CASEOH (Ferris wheel), https://sketchfab.com/3d-models/mothman-rig-d9d54ad8cfb5448d938ade7f549defe5 (`sporemoth`)
- "Mountain Orge" by SamThePie, https://sketchfab.com/3d-models/mountain-orge-f18e6fb4a07b445095b5fcb5bec7fa7a (`cakequake_behemoth`)
- "Mushroom Enemy Low Poly Animated" by psicodelik, https://sketchfab.com/3d-models/mushroom-enemy-low-poly-animated-b42d4282e8594866acf092f6937ceea2 (`glimmer_morel`)
- "Mushroom Merchant Animated" by Crazicide, https://sketchfab.com/3d-models/mushroom-merchant-animated-d7190f908dbf44178e60f303f20ce2cd (`sporeling`)
- "Mushroom Warrior" by Muru, https://sketchfab.com/3d-models/mushroom-warrior-143bf8087cac498bb8e99c21b961e972 (`elder_shroomhulk`)
- "One angery dragon boi" by ricocilliers, https://sketchfab.com/3d-models/one-angery-dragon-boi-e590e148d35e4e589c6aca7d5e87ab9e (`ember_hornet`)
- "Overlord" by DJMaesen, https://sketchfab.com/3d-models/overlord-4e61da8bb7f3440db3df42ee26c4b797 (`mycel_gravekeeper`)
- "phoenix bird" by NORBERTO-3D, https://sketchfab.com/3d-models/phoenix-bird-844ba0cf144a413ea92c779f18912042 (`flarebeak`)
- "Pig Demon" by Lexington Dath, https://sketchfab.com/3d-models/pig-demon-bba636efaee04b3ea988b2ae4487cfc1 (`magma_hog`)
- "Red Gummy Bear" by Urielgc, https://sketchfab.com/3d-models/red-gummy-bear-326120e2a8174590925622fcef09e3c8 (`gummy_cub`)
- "Sheep" by kenchoo, https://sketchfab.com/3d-models/sheep-08b05ae799d947f1a68c49b2d661eb53 (`cotton_sheep`)
- "Skeleton Dragon" by LivindorCreation, https://sketchfab.com/3d-models/skeleton-dragon-0ae92a30d2c242069acd61ed432f6c32 (`rimewing`)
- "Skeleton Lord" by DJMaesen, https://sketchfab.com/3d-models/skeleton-lord-a3f7b44275cf4c489ad62c535268ac16 (`snowdrift_sage`)
- "Snake" by Vasian-Digital3D, https://sketchfab.com/3d-models/snake-fb3d63df2e404ee38621f30cf3da1f5d (`taffy_serpent`)
- "Snapping Venus Flytrap" by Ray, https://sketchfab.com/3d-models/snapping-venus-flytrap-b4e7634aedba4220be9b5bd8baf60a72 (`bog_biter`)
- "Snowman" by LostBoyz2078, https://sketchfab.com/3d-models/snowman-e5875de2c3084478836a12a37edac354 (`snowman`)
- "Sorceress" by rudolfs, https://sketchfab.com/3d-models/sorceress-b4fcc5cda7124489beada46851676d15 (`hailmother_ysra`)
- "Spider animated character" by TheGameAssets, https://sketchfab.com/3d-models/spider-animated-character-746f5c5173ce4f47ad0970b62ee4106e (`ashmite`)
- "Spiderthing take 3" by Rasmus, https://sketchfab.com/3d-models/spiderthing-take-3-10bb4cf49d304d64afd2b829666f6caf (`carrion_hound`)
- "STEGO" by seth the yutyrannus, https://sketchfab.com/3d-models/stego-b07eb05fa95c413bb928eb2ffbdc9523 (`rimeback_stegosaur`)
- "Stelae knight" by Muru, https://sketchfab.com/3d-models/stelae-knight-0a795ae613f2496e955974ca37bf1e94 (`the_rot_king`)
- "Strong Knight" by DJMaesen, https://sketchfab.com/3d-models/strong-knight-9d912e0fedb44b619fbd2a083bbf174f (`bastion_last_wall`)
- "Stylized Flying Bee Bird Rigged" by Imagigoo, https://sketchfab.com/3d-models/stylized-flying-bee-bird-rigged-dc6e35992a79471d890fa9bf558e3b25 (`leaf_finch`)
- "TechnoDemon" by Grigorii Ischenko, https://sketchfab.com/3d-models/technodemon-dc591fa01da2472d825eb20cdcc8e1b5 (`blazehorn`)
- "The Kraken" by Fabian van Dorst, https://sketchfab.com/3d-models/the-kraken-55d900af1bfa460fb0f9304ab9fc594b (`jelly_fish`)
- "Toad Warrior" by SmugglersStudio, https://sketchfab.com/3d-models/toad-warrior-93d113fb565e4ccfbf72bfd86a2ead43 (`bog_toad`)
- "Toxic Toby | DAE Stylized Creation" by the_Thorminator, https://sketchfab.com/3d-models/toxic-toby-dae-stylized-creation-e3f97c8265ad4ad1845880a6869e24ea (`pain_shroom`)
- "Treeman" by DJMaesen, https://sketchfab.com/3d-models/treeman-e3a094316a8c4820a94d271afffe497c (`rootstalker`)
- "Troll" by DJMaesen, https://sketchfab.com/3d-models/troll-8621813ed6c24f569f109ca1ac7ba609 (`moss_ape_matriarch`)
- "Troll" by SJunior3d, https://sketchfab.com/3d-models/troll-bceb1cb47186457c8571a23e6aff1b8e (`tundra_stomper`)
- "Watcher of The Eternal - Stylized animated model" by Meleagors, https://sketchfab.com/3d-models/watcher-of-the-eternal-stylized-animated-model-01769a530f1e4b868d3d54f03f6aa99b (`shadow_peddler`)
- "Werewolf - IDLE [MESHY]" by Ethan Cox, https://sketchfab.com/3d-models/werewolf-idle-meshy-c616d39804b44de8a020d631916e1f76 (`snow_wolf`)
- "Whale of the veil - Stylized animated model" by Meleagors, https://sketchfab.com/3d-models/whale-of-the-veil-stylized-animated-model-7a54c3e8514647bf852f07aa27b0c203 (`aurora_skywhale`)
- "White Tiger (RIGGED ANIMATED)" by MotionStreamStudios, https://sketchfab.com/3d-models/white-tiger-rigged-animated-9dd099d283e54f99b7cbd40b531b1a29 (`duchess_bonbonpaw`)
- "Worm Monster" by CR!STALLL, https://sketchfab.com/3d-models/worm-monster-5563066315694125b741901681d387c5 (`magmaw`)
- "Zombie" by pxltiger, https://sketchfab.com/3d-models/zombie-73ef58af341e46afba1da53366ed79cf (`mawra_grave_glutton`)
- "Zombie Warrior" by Aleksandr, https://sketchfab.com/3d-models/zombie-warrior-2457028ac0ca4214bd1f5dc3b9d11129 (`snowmite`)
