<!--
  DREAM ISLES CARD LIST. Edit this file to change cards; the game reads it every time it starts.
  To refresh the "> rules text" lines after editing (and tidy the file):
    ~/tools/godot/Godot_v4.7.2-stable_win64_console.exe --headless --path . --script res://tools/cards_md.gd

  Each card is a "## Name" heading (the name shown on the card) followed by "key: value" lines.
  A field you leave out gets its default (0, no, empty). "# Land" headings are only for finding
  your way around: the card's land is its land: line. Lines starting with > are the rules text the
  game shows, written by the tool above; editing them does nothing.

  Fields
    id:           the card's internal name. Don't change it (art, models and decks find cards by it).
                  A section with a new id is a new card. Removing a section does NOT delete a card:
                  it just goes back to its old built-in version.
    kind:         creature | building | spell
    land:         mushroom | ember | candy | frost | dunes | neutral
    cost, attack, health, level, spell_power:   whole numbers
    keywords:     comma list of guard, bubble, dash, venom, leech, flurry, hidden, second_wind,
                  sturdy, bask, hardened, charge, first_strike  (empty = none)
    tribe:        beast | flyer | blob | sprout | spirit  (empty = none)
    legendary, field, curse, allows_40:   yes/no (default no)
    collectible, deck_legal:              yes/no (default yes)
    merge_with, merges_into, follower:    another card's id
    note:         extra rules text shown first on the card
    effect:       one line per ability step:  effect: <when> <op> key=value key=value ...
                  e.g.  effect: on_play damage who=chosen_enemy_creature amount=3
                  keys: who amount amount2 keyword filter_kind filter_land combo cond card_id
                        tribe need gift need_cond scale scale_per option repeat
                  The whens, ops and whos the cards use today are listed below; copying a
                  line from a similar card is the easiest way to get one right.

  Building blocks (see the cards named after each for a working example)
    Choose one    give on_play steps option=1 or option=2; the player picks one when playing it.
                  Steps without option= always run.             (Fork in the Path, Twin Tides)
    For each      repeat=<count> runs the step once per point of the count:
                    effect: on_play damage who=random_enemy amount=1 repeat=all_creatures
                  counts: all_creatures own_creatures enemy_creatures hand enemy_hand own_deck
                          enemy_deck deaths own_deaths spells armour max_magic cards_played
                  (scale=<count> scale_per=N instead adds N to the amount per point.)
    Mill          op mill amount=N who=enemy_hero: the top N cards of that deck go to its discard.
    Copies        op copy_to_hand who=<creature>: a copy of that creature's card to your hand.
                  op clone who=<creature>: summon a copy of that creature on your side.
    If ...        need_cond=<name>:<number> makes a step happen only if it is true:
                    own_creatures_at_least enemy_creatures_at_least enemy_deck_at_most
                    enemy_hand_at_least hand_at_most hero_hp_at_most enemy_hero_hp_at_most
                    cards_played_at_least max_magic_at_least deaths_at_least
                  e.g.  effect: on_play mill who=enemy_hero amount=5 need_cond=enemy_hand_at_least:6
    Random        who=random_enemy (a creature or the hero), random_enemy_creature, random_own_creature

  Effect words in use
    when: after_damage aura end_of_turn field_aura field_end field_start in_hand on_any_death
          on_boop on_destroyed on_draw on_hurt on_level_up on_play start_of_turn
    op: add_to_hand armour bounce buff buff_hand clone copy_rival copy_to_hand cost_per_death
          damage dark_moon destroy doom double_stats drain draw dream_up echo echo_death freeze
          gain_magic give_keyword grow_magic heal hush land_draw lane_atk lane_damage_taken lane_hp
          lane_keyword mill move next_spell_twice no_quirk off_land_atk on_land_atk on_land_hp
          opposing_atk replay_spells resurrect return_building return_from_discard
          shuffle_into_deck spell_discount split_damage sprout_meadow steal_creature steal_hand
          summon swap temp_atk transform
    who: all_away_creatures all_creatures all_enemy_creatures all_own_creatures chosen_creature
          chosen_damaged_enemy chosen_discard_creature chosen_enemy_creature chosen_frozen_enemy
          chosen_own_creature chosen_own_empty_lane chosen_two_own_creatures
          chosen_undamaged_creature damaged_creature enemy_hero lane_creature opposing
          other_enemies own_hero own_on_land random_enemy same_target self

  Playing online: both players need the same cards, so share the edited file (the version check
  refuses a match between different card lists).
-->

# Mushroom Forest

## Spore Drifter
> Last Breath: Summon a 1/2 Sporeling.
id: spore_drifter
kind: creature
land: mushroom
level: 1
cost: 1
attack: 1
health: 2
keywords: 
tribe: flyer
effect: on_destroyed summon who=self amount=1 card_id=sporeling

## Bog Biter
> On play: Drain 1 from the opposing creature.
id: bog_biter
kind: creature
land: mushroom
level: 1
cost: 2
attack: 2
health: 2
keywords: 
tribe: beast
effect: on_play drain who=opposing amount=1

## Glowmoth
> Hidden. Merges with Sporeling.
id: glowmoth
kind: creature
land: mushroom
level: 1
cost: 2
attack: 2
health: 1
keywords: hidden
tribe: flyer
merge_with: sporeling
merges_into: sporemoth

## Leaf Finch
> Bask.
id: leaf_finch
kind: creature
land: mushroom
level: 1
cost: 2
attack: 2
health: 2
keywords: bask
tribe: flyer

## Mossback
> Guard. On play: Gain 2 armour. Merges with Barkbeetle.
id: mossback
kind: creature
land: mushroom
level: 1
cost: 2
attack: 1
health: 5
keywords: guard
tribe: blob
merge_with: barkbeetle
merges_into: mossback_colossus
effect: on_play armour who=own_hero amount=2

## Sporeling
> Venom. Boop: Heal this creature 2. Level up: Heal your hero 2. Merges with Glowmoth.
id: sporeling
kind: creature
land: mushroom
level: 1
cost: 2
attack: 1
health: 2
keywords: venom
tribe: sprout
merge_with: glowmoth
merges_into: sporemoth
effect: on_boop heal who=self amount=2
effect: on_level_up heal who=own_hero amount=2

## Barkbeetle
> On play: Give all your creatures +0/+1. Merges with Mossback.
id: barkbeetle
kind: creature
land: mushroom
level: 1
cost: 3
attack: 3
health: 3
keywords: 
tribe: beast
merge_with: mossback
merges_into: mossback_colossus
effect: on_play buff who=all_own_creatures amount2=1

## Bog Toad
> Sturdy. On play: Choose one: Gain 3 armour; or summon a 1/2 Sporeling.
id: bog_toad
kind: creature
land: mushroom
level: 1
cost: 3
attack: 2
health: 4
keywords: sturdy
tribe: beast
effect: on_play armour who=own_hero amount=3 option=1
effect: on_play summon who=own_hero amount=1 card_id=sporeling option=2

## Carrion Hound
> Whenever a creature dies, give this creature +1/+1.
id: carrion_hound
kind: creature
land: mushroom
level: 1
cost: 3
attack: 2
health: 3
keywords: 
tribe: beast
effect: on_any_death buff who=self amount=1 amount2=1

## Glimmer Morel
> Boop: Heal all your creatures 2. On play, if you control another Sprout: Gain 3 armour.
id: glimmer_morel
kind: creature
land: mushroom
level: 1
cost: 3
attack: 3
health: 4
keywords: 
tribe: sprout
effect: on_boop heal who=all_own_creatures amount=2
effect: on_play armour who=own_hero amount=3 tribe=sprout need=1

## Pain Shroom
> After this takes damage, draw a card.
id: pain_shroom
kind: creature
land: mushroom
level: 1
cost: 3
attack: 1
health: 4
keywords: 
tribe: sprout
effect: on_hurt draw who=own_hero amount=1

## Puffcap
> Second Wind. Boop: Heal your hero 2.
id: puffcap
kind: creature
land: mushroom
level: 1
cost: 3
attack: 2
health: 3
keywords: second_wind
tribe: sprout
effect: on_boop heal who=own_hero amount=2

## Grave Toad
> Last Breath: Deal 2 damage to all enemy creatures.
id: grave_toad
kind: creature
land: mushroom
level: 1
cost: 4
attack: 4
health: 4
keywords: 
tribe: beast
effect: on_destroyed damage who=all_enemy_creatures amount=2

## Moss Oracle
> On play: Dream Up a spell.
id: moss_oracle
kind: creature
land: mushroom
level: 1
cost: 4
attack: 3
health: 4
keywords: 
tribe: blob
effect: on_play dream_up who=own_hero filter_kind=spell

## Rootstalker
> Leech. On play: Heal your hero 2.
id: rootstalker
kind: creature
land: mushroom
level: 1
cost: 4
attack: 3
health: 5
keywords: leech
tribe: sprout
effect: on_play heal who=own_hero amount=2

## Mycel the Gravekeeper
> Your creatures' Last Breaths happen twice.
id: mycel_gravekeeper
kind: creature
land: mushroom
level: 2
cost: 5
attack: 3
health: 6
keywords: 
tribe: sprout
legendary: yes
effect: aura echo_death who=self

## Moss Ape Matriarch
> Battle-hardened. Comes with a 2/2 Leaf Finch follower.
id: moss_ape_matriarch
kind: creature
land: mushroom
level: 2
cost: 6
attack: 5
health: 6
keywords: hardened
tribe: beast
follower: leaf_finch

## The Rot King
> On play: Deal 1 damage to all enemy creatures. Whenever a creature dies, give this creature +2/+2.
id: the_rot_king
kind: creature
land: mushroom
level: 2
cost: 6
attack: 4
health: 5
keywords: 
tribe: spirit
legendary: yes
effect: on_play damage who=all_enemy_creatures amount=1
effect: on_any_death buff who=self amount=2 amount2=2

## Elder Shroomhulk
> Guard. Second Wind. Boop: Heal all your creatures 3.
id: elder_shroomhulk
kind: creature
land: mushroom
level: 2
cost: 7
attack: 5
health: 8
keywords: guard, second_wind
tribe: sprout
effect: on_boop heal who=all_own_creatures amount=3

## Mycelia, Spore Weaver
> Last Breath: Summon every other creature of yours with Last Breath that died this game.
id: mycelia_spore_weaver
kind: creature
land: mushroom
level: 2
cost: 9
attack: 7
health: 9
keywords: 
tribe: sprout
legendary: yes
effect: on_destroyed resurrect who=self amount=4 keyword=last_breath

## Ancient Hollowneck
> On play: Summon three 1/2 Sporelings.
id: ancient_hollowneck
kind: creature
land: mushroom
level: 2
cost: 10
attack: 9
health: 10
keywords: 
tribe: beast
effect: on_play summon who=own_hero amount=3 card_id=sporeling

## Fairy Ring
> The creature in this lane has Leech.
id: fairy_ring
kind: building
land: mushroom
cost: 2
effect: aura lane_keyword who=lane_creature keyword=leech

## Spore Hut
> Start of your turn: Heal the creature in this lane 2.
id: spore_hut
kind: building
land: mushroom
cost: 2
effect: start_of_turn heal who=lane_creature amount=2

## Glowcap Lantern
> The creature in this lane has +2 HP and Guard.
id: glowcap_lantern
kind: building
land: mushroom
cost: 3
effect: aura lane_hp who=lane_creature amount=2
effect: aura lane_keyword who=lane_creature keyword=guard

## Bark Shield
> Gain 4 armour.
id: bark_shield
kind: spell
land: mushroom
cost: 1
effect: on_play armour who=own_hero amount=4

## Rain of Spores
> Heal one of your creatures 4.
id: rain_of_spores
kind: spell
land: mushroom
cost: 1
effect: on_play heal who=chosen_own_creature amount=4

## Seed Pod
> Dream Up a Mushroom Forest card.
id: seed_pod
kind: spell
land: mushroom
cost: 1
effect: on_play dream_up who=own_hero filter_land=mushroom

## Spore Burst
> Deal 1 damage to all creatures.
id: spore_burst
kind: spell
land: mushroom
cost: 1
effect: on_play damage who=all_creatures amount=1

## Bark Coat
> Give a creature +2/+2 and give it Guard.
id: bark_coat
kind: spell
land: mushroom
cost: 2
effect: on_play buff who=chosen_creature amount=2 amount2=2
effect: on_play give_keyword who=same_target keyword=guard

## Deep Roots
> Gain 1 max magic.
id: deep_roots
kind: spell
land: mushroom
cost: 2
effect: on_play grow_magic who=own_hero amount=1

## Fungal Feast
> Destroy one of your creatures. Draw 2 cards.
id: fungal_feast
kind: spell
land: mushroom
cost: 2
effect: on_play destroy who=chosen_own_creature
effect: on_play draw who=own_hero amount=2

## Regrowth
> Return a creature from your discard pile to your hand.
id: regrowth
kind: spell
land: mushroom
cost: 2
effect: on_play return_from_discard who=chosen_discard_creature

## Spore Cache
> Heal your hero 2. Shuffle five Healing Spores into your deck.
id: spore_cache
kind: spell
land: mushroom
cost: 2
effect: on_play heal who=own_hero amount=2
effect: on_play shuffle_into_deck who=own_hero amount=5 card_id=healing_spore

## Grave Bloom
> Summon a random creature of yours that died this game.
id: grave_bloom
kind: spell
land: mushroom
cost: 3
effect: on_play resurrect who=own_hero amount=1

## Grove Roar
> Give all your creatures +2 ATK this turn.
id: grove_roar
kind: spell
land: mushroom
cost: 3
effect: on_play temp_atk who=all_own_creatures amount=2

## Mycelium Feast
> Heal your hero 2 for each creature you control. Draw a card.
id: mycelium_feast
kind: spell
land: mushroom
cost: 3
effect: on_play heal who=own_hero amount=2 repeat=own_creatures
effect: on_play draw who=own_hero amount=1

## Spore Bloom
> Field. Start of each turn: That player's first Meadow lane grows into Mushroom Forest. Creatures on Mushroom Forest have +1 HP.
id: spore_bloom
kind: spell
land: mushroom
cost: 3
field: yes
effect: field_start sprout_meadow who=own_hero
effect: field_aura on_land_hp who=own_hero amount=1 filter_land=mushroom

## Necrospore
> Deal 2 damage to all creatures. If 4 or more creatures died this game: Draw 2 cards.
id: necrospore
kind: spell
land: mushroom
cost: 4
effect: on_play damage who=all_creatures amount=2
effect: on_play draw who=own_hero amount=2 need_cond=deaths_at_least:4

## Thorn Lash
> Deal 4 damage to an enemy creature. Deal 1 damage to every other enemy.
id: thorn_lash
kind: spell
land: mushroom
cost: 4
effect: on_play damage who=chosen_enemy_creature amount=4
effect: on_play damage who=other_enemies amount=1

## Mycelium Call
> Summon three 1/2 Sporelings.
id: mycelium_call
kind: spell
land: mushroom
cost: 5
effect: on_play summon who=own_hero amount=3 card_id=sporeling

## Spore Mirror
> Summon a copy of a creature.
id: spore_mirror
kind: spell
land: mushroom
cost: 5
effect: on_play clone who=chosen_creature

## Mourning Toll
> Deal damage equal to the number of your creatures that died this game to all enemy creatures.
id: mourning_toll
kind: spell
land: mushroom
cost: 6
effect: on_play damage who=all_enemy_creatures scale=own_deaths

## Mother Mycelium
> Summon 4 random creatures of yours that died this game.
id: mother_mycelium
kind: spell
land: mushroom
cost: 7
legendary: yes
effect: on_play resurrect who=own_hero amount=4

## Rot Harvest
> Costs 1 less for each creature that died this game. Deal 3 damage to all creatures.
id: rot_harvest
kind: spell
land: mushroom
cost: 7
effect: in_hand cost_per_death who=own_hero amount=1
effect: on_play damage who=all_creatures amount=3

## Sporemoth
> Merged form of Glowmoth + Sporeling. Venom. Hidden. Boop: Heal this creature 2. Level up: Heal your hero 2.
id: sporemoth
kind: creature
land: mushroom
level: 1
cost: 4
attack: 4
health: 3
keywords: venom, hidden
tribe: sprout
collectible: no
effect: on_boop heal who=self amount=2
effect: on_level_up heal who=own_hero amount=2

## Mossback Colossus
> Merged form of Barkbeetle + Mossback. Guard. When merged: Gain 2 armour. Give all your creatures +0/+1.
id: mossback_colossus
kind: creature
land: mushroom
level: 1
cost: 5
attack: 4
health: 8
keywords: guard
tribe: blob
collectible: no
effect: on_play armour who=own_hero amount=2
effect: on_play buff who=all_own_creatures amount2=1

## Healing Spore
> When drawn: Heal your hero 3.
id: healing_spore
kind: spell
land: mushroom
cost: 0
collectible: no
deck_legal: no
effect: on_draw heal who=own_hero amount=3

# Ember Flats

## Cinderpup
> Dash. On play, if you control another Beast: Give this creature +1/+1. Level up: Give this creature Flurry. Merges with Emberkit.
id: cinderpup
kind: creature
land: ember
level: 1
cost: 1
attack: 2
health: 1
keywords: dash
tribe: beast
merge_with: emberkit
merges_into: twinflame_hound
effect: on_play buff who=self amount=1 amount2=1 tribe=beast need=1
effect: on_level_up give_keyword who=self keyword=flurry

## Hot Head
> On play: Deal 2 damage to your hero.
id: hot_head
kind: creature
land: ember
level: 1
cost: 1
attack: 3
health: 2
keywords: 
tribe: beast
effect: on_play damage who=own_hero amount=2

## Ashmite
> Spell Power +1. Boop: Deal 1 damage to the opposing creature.
id: ashmite
kind: creature
land: ember
level: 1
cost: 2
attack: 2
health: 2
spell_power: 1
keywords: 
tribe: flyer
effect: on_boop damage who=opposing amount=1

## Cinder Wisp
> Boop: Deal 1 damage to an enemy creature. Merges with Magmaw.
id: cinder_wisp
kind: creature
land: ember
level: 1
cost: 2
attack: 1
health: 3
keywords: 
tribe: spirit
merge_with: magmaw
merges_into: magma_wraith
effect: on_boop damage who=chosen_enemy_creature amount=1

## Ember Hornet
> On play: Deal 2 damage randomly split among enemies.
id: ember_hornet
kind: creature
land: ember
level: 1
cost: 2
attack: 2
health: 2
keywords: 
tribe: flyer
effect: on_play split_damage who=own_hero amount=2

## Emberkit
> After this takes damage, give this creature +1/+0. Merges with Cinderpup.
id: emberkit
kind: creature
land: ember
level: 1
cost: 2
attack: 2
health: 2
keywords: 
tribe: beast
merge_with: cinderpup
merges_into: twinflame_hound
effect: on_hurt buff who=self amount=1

## Ember Wyrmling
> Bask. On play: Choose one: Deal 2 damage to an enemy creature; or give this creature +1/+1.
id: ember_wyrmling
kind: creature
land: ember
level: 1
cost: 3
attack: 3
health: 3
keywords: bask
tribe: flyer
effect: on_play damage who=chosen_enemy_creature amount=2 option=1
effect: on_play buff who=self amount=1 amount2=1 option=2

## Flame Tiki
> Spell Power +1. Boop: Deal 2 damage randomly split among enemies.
id: flame_tiki
kind: creature
land: ember
level: 1
cost: 3
attack: 2
health: 4
spell_power: 1
keywords: 
tribe: spirit
effect: on_boop split_damage who=own_hero amount=2

## Flarebeak
> Dash. Level up: Deal 1 damage to the enemy hero.
id: flarebeak
kind: creature
land: ember
level: 1
cost: 3
attack: 3
health: 3
keywords: dash
tribe: flyer
effect: on_level_up damage who=enemy_hero amount=1

## Magma Hog
> Sturdy.
id: magma_hog
kind: creature
land: ember
level: 1
cost: 4
attack: 3
health: 5
keywords: sturdy
tribe: beast

## Magmaw
> Boop: Deal 2 damage to the enemy hero. Merges with Cinder Wisp.
id: magmaw
kind: creature
land: ember
level: 1
cost: 4
attack: 4
health: 4
keywords: 
tribe: spirit
merge_with: cinder_wisp
merges_into: magma_wraith
effect: on_boop damage who=enemy_hero amount=2

## Blazehorn
> Charge. On play: Deal 2 damage to the opposing creature.
id: blazehorn
kind: creature
land: ember
level: 2
cost: 5
attack: 5
health: 4
keywords: charge
tribe: beast
effect: on_play damage who=opposing amount=2

## Magma Chieftain
> Battle-hardened. Comes with a 2/1 Cinderpup follower.
id: magma_chieftain
kind: creature
land: ember
level: 2
cost: 6
attack: 5
health: 5
keywords: hardened
tribe: beast
follower: cinderpup

## Cinder Fiend
> Spell Power +2. On play: Your next spell happens twice.
id: cinder_fiend
kind: creature
land: ember
level: 2
cost: 7
attack: 6
health: 5
spell_power: 2
keywords: 
tribe: spirit
legendary: yes
effect: on_play next_spell_twice who=own_hero amount=1

## Inferno Drake
> Spell Power +1. Boop: Deal 2 damage to all enemy creatures.
id: inferno_drake
kind: creature
land: ember
level: 2
cost: 7
attack: 6
health: 6
spell_power: 1
keywords: 
tribe: flyer
effect: on_boop damage who=all_enemy_creatures amount=2

## Vexa, the Grudgekeeper
> On play: Deal 1 damage to the enemy hero, +1 for each time your hero took damage this game.
id: vexa_grudgekeeper
kind: creature
land: ember
level: 2
cost: 7
attack: 5
health: 5
keywords: 
tribe: spirit
legendary: yes
effect: on_play damage who=enemy_hero amount=1 scale=hero_hits

## Pyrrhos, Spellstorm Stallion
> On play: Deal damage equal to the number of spells you've cast this game randomly split among enemies.
id: pyrrhos_spellstorm
kind: creature
land: ember
level: 2
cost: 8
attack: 6
health: 6
keywords: 
tribe: beast
legendary: yes
effect: on_play split_damage who=own_hero scale=spells

## Ignis, the Ember Storm
> On play: Deal 8 damage randomly split among enemies. On play, if you've cast 5+ Ember Flats spells this game: Deal 8 damage randomly split among enemies.
id: ignis_ember_storm
kind: creature
land: ember
level: 2
cost: 9
attack: 6
health: 6
keywords: 
tribe: flyer
legendary: yes
effect: on_play split_damage who=own_hero amount=8
effect: on_play split_damage who=own_hero amount=8 need_cond=spells_of_land_at_least:1:5

## Molten Titan
> On play: Deal 3 damage to all enemy creatures.
id: molten_titan
kind: creature
land: ember
level: 2
cost: 10
attack: 10
health: 10
keywords: 
tribe: beast
effect: on_play damage who=all_enemy_creatures amount=3

## Bellows Forge
> Start of your turn: Deal 1 damage to the creature in this lane and give it +2/+0.
id: bellows_forge
kind: building
land: ember
cost: 2
effect: start_of_turn damage who=lane_creature amount=1
effect: start_of_turn buff who=same_target amount=2

## Kiln Tower
> The creature in this lane has +2 ATK.
id: kiln_tower
kind: building
land: ember
cost: 2
effect: aura lane_atk who=lane_creature amount=2

## Smokestack
> End of your turn: Deal 1 damage to the enemy hero.
id: smokestack
kind: building
land: ember
cost: 2
effect: end_of_turn damage who=enemy_hero amount=1

## Stoke
> Deal 1 damage to one of your creatures and give it +2/+0.
id: stoke
kind: spell
land: ember
cost: 0
effect: on_play damage who=chosen_own_creature amount=1
effect: on_play buff who=same_target amount=2

## Ember Pact
> Deal 3 damage to your hero. Draw 2 cards.
id: ember_pact
kind: spell
land: ember
cost: 1
effect: on_play damage who=own_hero amount=3
effect: on_play draw who=own_hero amount=2

## Overcharge
> Your next spell happens twice.
id: overcharge
kind: spell
land: ember
cost: 1
effect: on_play next_spell_twice who=own_hero amount=1

## Overheat
> Give one of your creatures +4/+4 and destroy it at the end of your turn.
id: overheat
kind: spell
land: ember
cost: 1
effect: on_play buff who=chosen_own_creature amount=4 amount2=4
effect: on_play doom who=same_target

## Spark Scroll
> Dream Up an Ember Flats card.
id: spark_scroll
kind: spell
land: ember
cost: 1
effect: on_play dream_up who=own_hero filter_land=ember

## Cinder Barrage
> Deal 3 damage randomly split among enemies.
id: cinder_barrage
kind: spell
land: ember
cost: 2
effect: on_play split_damage who=own_hero amount=3

## Ember Cache
> Deal 1 damage to the enemy hero. Shuffle five Ember Sparks into your deck.
id: ember_cache
kind: spell
land: ember
cost: 2
effect: on_play damage who=enemy_hero amount=1
effect: on_play shuffle_into_deck who=own_hero amount=5 card_id=ember_spark

## Finish Off
> Destroy a damaged enemy creature.
id: finish_off
kind: spell
land: ember
cost: 2
effect: on_play destroy who=chosen_damaged_enemy

## Fireball
> Deal 3 damage to a creature.
id: fireball
kind: spell
land: ember
cost: 2
effect: on_play damage who=chosen_creature amount=3

## Grudge Bolt
> Deal 1 damage to a creature, +1 for each time your hero took damage this game.
id: grudge_bolt
kind: spell
land: ember
cost: 2
effect: on_play damage who=chosen_creature amount=1 scale=hero_hits

## Hex of Cinders
> Shuffle five Smolders into your rival's deck. Deal 2 damage to the enemy hero.
id: hex_of_cinders
kind: spell
land: ember
cost: 2
effect: on_play shuffle_into_deck who=enemy_hero amount=5 card_id=smolder
effect: on_play damage who=enemy_hero amount=2

## Kindle
> Deal 3 damage to a creature. Combo: Dream Up an Ember Flats card.
id: kindle
kind: spell
land: ember
cost: 2
effect: on_play damage who=chosen_creature amount=3
effect: on_play dream_up who=own_hero filter_land=ember combo=yes

## Kindle Pups
> Summon two 2/1 Cinderpups.
id: kindle_pups
kind: spell
land: ember
cost: 3
effect: on_play summon who=own_hero amount=2 card_id=cinderpup

## Lava Wave
> Deal 2 damage to all enemy creatures. If you're holding an Ember Flats card: Deal 2 damage to the enemy hero.
id: lava_wave
kind: spell
land: ember
cost: 3
effect: on_play damage who=all_enemy_creatures amount=2
effect: on_play damage who=enemy_hero amount=2 need_cond=holding_land:1

## Cinder Chorus
> Deal 1 damage to a random enemy for each creature on the board.
id: cinder_chorus
kind: spell
land: ember
cost: 4
effect: on_play damage who=random_enemy amount=1 repeat=all_creatures

## Ember Rain
> Deal 2 damage to all enemy creatures.
id: ember_rain
kind: spell
land: ember
cost: 4
effect: on_play damage who=all_enemy_creatures amount=2

## Volcano
> Field. Creatures on Ember Flats have +1 ATK. End of each turn: Deal 1 damage to that player's creatures on Frostpeak.
id: volcano
kind: spell
land: ember
cost: 4
field: yes
effect: field_aura on_land_atk who=own_hero amount=1 filter_land=ember
effect: field_end damage who=own_on_land amount=1 filter_land=frost

## Firestorm
> Deal 6 damage randomly split among enemies.
id: firestorm
kind: spell
land: ember
cost: 5
effect: on_play split_damage who=own_hero amount=6

## Cataclysm
> Deal 10 damage randomly split among enemies. Deal 2 damage to all enemy creatures.
id: cataclysm
kind: spell
land: ember
cost: 9
legendary: yes
effect: on_play split_damage who=own_hero amount=10
effect: on_play damage who=all_enemy_creatures amount=2

## Twinflame Hound
> Merged form of Emberkit + Cinderpup. Dash. When merged: Give this creature +1/+1. After this takes damage, give this creature +1/+0. Level up: Give this creature Flurry.
id: twinflame_hound
kind: creature
land: ember
level: 1
cost: 3
attack: 4
health: 3
keywords: dash
tribe: beast
collectible: no
effect: on_play buff who=self amount=1 amount2=1
effect: on_hurt buff who=self amount=1
effect: on_level_up give_keyword who=self keyword=flurry

## Magma Wraith
> Merged form of Magmaw + Cinder Wisp. Boop: Deal 1 damage to an enemy creature. Deal 2 damage to the enemy hero.
id: magma_wraith
kind: creature
land: ember
level: 2
cost: 6
attack: 5
health: 6
keywords: 
tribe: spirit
collectible: no
effect: on_boop damage who=chosen_enemy_creature amount=1
effect: on_boop damage who=enemy_hero amount=2

## Ember Spark
> When drawn: Deal 2 damage to the enemy hero.
id: ember_spark
kind: spell
land: ember
cost: 0
collectible: no
deck_legal: no
effect: on_draw damage who=enemy_hero amount=2

## Smolder
> When drawn: Deal 3 damage to your hero.
id: smolder
kind: spell
land: ember
cost: 0
collectible: no
deck_legal: no
curse: yes
effect: on_draw damage who=own_hero amount=3

# Candy Hills

## Gummy Cub
> On play, if you control another Blob: Draw a card. Merges with Gumdrop.
id: gummy_cub
kind: creature
land: candy
level: 1
cost: 1
attack: 1
health: 3
keywords: 
tribe: blob
merge_with: gumdrop
merges_into: gummy_goliath
effect: on_play draw who=own_hero amount=1 tribe=blob need=1

## Sprinkle Sprite
> On play: Give the creatures in your hand +1/+1.
id: sprinkle_sprite
kind: creature
land: candy
level: 1
cost: 1
attack: 1
health: 1
keywords: 
tribe: flyer
effect: on_play buff_hand who=own_hero amount=1 amount2=1

## Cotton Puff
> Bubble. Merges with Lollibat.
id: cotton_puff
kind: creature
land: candy
level: 1
cost: 2
attack: 2
health: 2
keywords: bubble
tribe: flyer
merge_with: lollibat
merges_into: candyfloss_bat

## Gumdrop
> Boop: Draw a card. Merges with Gummy Cub.
id: gumdrop
kind: creature
land: candy
level: 1
cost: 2
attack: 2
health: 4
keywords: 
tribe: blob
merge_with: gummy_cub
merges_into: gummy_goliath
effect: on_boop draw who=own_hero amount=1

## Jelly Fish
> Bubble.
id: jelly_fish
kind: creature
land: candy
level: 1
cost: 2
attack: 2
health: 2
keywords: bubble
tribe: blob

## Sugar Smuggler
> Hidden. On play, Combo: Draw a card.
id: sugar_smuggler
kind: creature
land: candy
level: 1
cost: 2
attack: 2
health: 2
keywords: hidden
tribe: spirit
effect: on_play draw who=own_hero amount=1 combo=yes

## Taffy Snail
> On play: Gain 1 magic. On play, if you control 2 other Blobs: Gain 1 magic.
id: taffy_snail
kind: creature
land: candy
level: 1
cost: 2
attack: 3
health: 4
keywords: 
tribe: blob
effect: on_play gain_magic who=own_hero amount=1
effect: on_play gain_magic who=own_hero amount=1 tribe=blob need=2

## Gumdrop Baker
> On play: Add two Sweet Treats to your hand.
id: gumdrop_baker
kind: creature
land: candy
level: 1
cost: 3
attack: 2
health: 4
keywords: 
tribe: blob
effect: on_play add_to_hand who=own_hero amount=2 card_id=sweet_treat

## Lollibat
> Flurry. Boop: Move this creature to one of your empty lanes. Merges with Cotton Puff.
id: lollibat
kind: creature
land: candy
level: 1
cost: 3
attack: 2
health: 4
keywords: flurry
tribe: flyer
merge_with: cotton_puff
merges_into: candyfloss_bat
effect: on_boop move who=chosen_own_empty_lane

## Sugar Sprite
> Hidden. On play, Combo: Return the opposing building to its owner's hand. Level up: Draw a card.
id: sugar_sprite
kind: creature
land: candy
level: 1
cost: 3
attack: 3
health: 3
keywords: hidden
tribe: spirit
effect: on_play return_building who=opposing combo=yes
effect: on_level_up draw who=own_hero amount=1

## Taffy Serpent
> Sturdy.
id: taffy_serpent
kind: creature
land: candy
level: 1
cost: 3
attack: 2
health: 5
keywords: sturdy
tribe: blob

## Cotton Sheep
> Bask. On play: Choose one: Heal your hero 4; or give all your creatures +0/+1.
id: cotton_sheep
kind: creature
land: candy
level: 1
cost: 4
attack: 3
health: 4
keywords: bask
tribe: beast
effect: on_play heal who=own_hero amount=4 option=1
effect: on_play buff who=all_own_creatures amount2=1 option=2

## Jellywobble
> Last Breath: Draw 2 cards.
id: jellywobble
kind: creature
land: candy
level: 1
cost: 4
attack: 4
health: 6
keywords: 
tribe: blob
effect: on_destroyed draw who=own_hero amount=2

## Sugar Hoarder
> On play: This gets +1/+1 for each card in your hand.
id: sugar_hoarder
kind: creature
land: candy
level: 1
cost: 4
attack: 2
health: 2
keywords: 
tribe: flyer
effect: on_play buff who=self scale=hand

## Twinstripe Peppermare
> Your on-play effects happen twice.
id: twinstripe_peppermare
kind: creature
land: candy
level: 2
cost: 5
attack: 3
health: 5
keywords: 
tribe: beast
legendary: yes
effect: aura echo who=self

## Bonbon Behemoth
> On play: Dream Up a Candy Hills card. Boop: Draw 2 cards.
id: bonbon_behemoth
kind: creature
land: candy
level: 2
cost: 6
attack: 6
health: 7
keywords: 
tribe: beast
effect: on_play dream_up who=own_hero filter_land=candy
effect: on_boop draw who=own_hero amount=2

## Taffy Wolf Matron
> Battle-hardened. First Strike. Comes with a 1/3 Gummy Cub follower.
id: taffy_wolf_matron
kind: creature
land: candy
level: 2
cost: 6
attack: 5
health: 6
keywords: hardened, first_strike
tribe: beast
follower: gummy_cub

## Bonbon Unicorn Queen
> On play, if your deck started with no duplicates: Summon three 3/4 Taffy Snails.
id: bonbon_unicorn_queen
kind: creature
land: candy
level: 2
cost: 7
attack: 5
health: 7
keywords: 
tribe: beast
legendary: yes
effect: on_play summon who=own_hero amount=3 card_id=taffy_snail need_cond=start_no_dupes

## Duchess Bonbonpaw
> On play: Add two Sweet Treats to your hand. This gets +1/+1 for each card in your hand.
id: duchess_bonbonpaw
kind: creature
land: candy
level: 2
cost: 7
attack: 4
health: 4
keywords: 
tribe: beast
legendary: yes
effect: on_play add_to_hand who=own_hero amount=2 card_id=sweet_treat
effect: on_play buff who=self scale=hand

## Cakequake Behemoth
> On play: Give the creatures in your hand +2/+2.
id: cakequake_behemoth
kind: creature
land: candy
level: 2
cost: 9
attack: 8
health: 9
keywords: 
tribe: beast
effect: on_play buff_hand who=own_hero amount=2 amount2=2

## Sugar Shack
> The creature in this lane has +1 ATK and +1 HP.
id: sugar_shack
kind: building
land: candy
cost: 1
effect: aura lane_atk who=lane_creature amount=1
effect: aura lane_hp who=lane_creature amount=1

## Candy Mill
> Start of your turn: Gain 1 magic.
id: candy_mill
kind: building
land: candy
cost: 2
effect: start_of_turn gain_magic who=own_hero amount=1

## Gingerbread Gate
> The creature in this lane has Guard and +2 HP.
id: gingerbread_gate
kind: building
land: candy
cost: 2
effect: aura lane_keyword who=lane_creature keyword=guard
effect: aura lane_hp who=lane_creature amount=2

## Sugar High
> Your next spell this turn costs 2 less.
id: sugar_high
kind: spell
land: candy
cost: 0
effect: on_play spell_discount who=own_hero amount=2

## Cavity Hex
> Add two Toothaches to your rival's hand.
id: cavity_hex
kind: spell
land: candy
cost: 1
effect: on_play add_to_hand who=enemy_hero amount=2 card_id=toothache

## Lucky Wrapper
> Dream Up a Candy Hills card.
id: lucky_wrapper
kind: spell
land: candy
cost: 1
effect: on_play dream_up who=own_hero filter_land=candy

## Sugar Rush
> Draw 2 cards.
id: sugar_rush
kind: spell
land: candy
cost: 1
effect: on_play draw who=own_hero amount=2

## Sugar Shiv
> Deal 2 damage to an undamaged creature.
id: sugar_shiv
kind: spell
land: candy
cost: 1
effect: on_play damage who=chosen_undamaged_creature amount=2

## Sugar Stash
> Shuffle five Sugar Drops into your deck.
id: sugar_stash
kind: spell
land: candy
cost: 1
effect: on_play shuffle_into_deck who=own_hero amount=5 card_id=sugar_drop

## Swap Trick
> Swap two of your creatures between lanes. Combo: Draw a card.
id: swap_trick
kind: spell
land: candy
cost: 1
effect: on_play swap who=chosen_two_own_creatures
effect: on_play draw who=own_hero amount=1 combo=yes

## Bakery Rush
> Give the creatures in your hand +2/+2.
id: bakery_rush
kind: spell
land: candy
cost: 2
effect: on_play buff_hand who=own_hero amount=2 amount2=2

## Candy Shell
> Gain 3 armour. Draw a card.
id: candy_shell
kind: spell
land: candy
cost: 2
effect: on_play armour who=own_hero amount=3
effect: on_play draw who=own_hero amount=1

## Cookie Jar
> Add three Sweet Treats to your hand.
id: cookie_jar
kind: spell
land: candy
cost: 2
effect: on_play add_to_hand who=own_hero amount=3 card_id=sweet_treat

## Jawbreaker
> Deal 2 damage to a creature. Combo: deal 2 more damage to it.
id: jawbreaker
kind: spell
land: candy
cost: 2
effect: on_play damage who=chosen_creature amount=2
effect: on_play damage who=same_target amount=2 combo=yes

## Mirror Bonbon
> Add a copy of a creature to your hand.
id: mirror_bonbon
kind: spell
land: candy
cost: 2
effect: on_play copy_to_hand who=chosen_creature

## Taffy Pull
> Return an enemy creature to its owner's hand.
id: taffy_pull
kind: spell
land: candy
cost: 2
effect: on_play bounce who=chosen_enemy_creature

## Party Favors
> Add a Sweet Treat to your hand. Give the creatures in your hand +1/+1.
id: party_favors
kind: spell
land: candy
cost: 3
effect: on_play add_to_hand who=own_hero amount=1 card_id=sweet_treat
effect: on_play buff_hand who=own_hero amount=1 amount2=1

## Sugar Rain
> Field. Start of each turn: If that player has a creature on Candy Hills, they draw a card.
id: sugar_rain
kind: spell
land: candy
cost: 3
field: yes
effect: field_start land_draw who=own_hero amount=1 filter_land=candy

## Gumdrop Parade
> Summon two 2/4 Gumdrops.
id: gumdrop_parade
kind: spell
land: candy
cost: 4
effect: on_play summon who=own_hero amount=2 card_id=gumdrop

## Grand Confection
> Give all your creatures +3/+3. Give all your creatures Dash.
id: grand_confection
kind: spell
land: candy
cost: 6
legendary: yes
effect: on_play buff who=all_own_creatures amount=3 amount2=3
effect: on_play give_keyword who=all_own_creatures keyword=dash

## Gummy Goliath
> Merged form of Gumdrop + Gummy Cub. When merged: Draw a card. Boop: Draw a card.
id: gummy_goliath
kind: creature
land: candy
level: 1
cost: 3
attack: 4
health: 7
keywords: 
tribe: blob
collectible: no
effect: on_play draw who=own_hero amount=1
effect: on_boop draw who=own_hero amount=1

## Candyfloss Bat
> Merged form of Lollibat + Cotton Puff. Bubble. Flurry. Boop: Move this creature to one of your empty lanes.
id: candyfloss_bat
kind: creature
land: candy
level: 1
cost: 5
attack: 4
health: 5
keywords: bubble, flurry
tribe: flyer
collectible: no
effect: on_boop move who=chosen_own_empty_lane

## Sugar Drop
> When drawn: Gain 1 magic.
id: sugar_drop
kind: spell
land: candy
cost: 0
collectible: no
deck_legal: no
effect: on_draw gain_magic who=own_hero amount=1

## Sweet Treat
> Heal your hero 2.
id: sweet_treat
kind: spell
land: candy
cost: 0
collectible: no
deck_legal: no
effect: on_play heal who=own_hero amount=2

## Toothache
> Deal 1 damage to your hero.
id: toothache
kind: spell
land: candy
cost: 1
collectible: no
deck_legal: no
curse: yes
effect: on_play damage who=own_hero amount=1

# Frostpeak

## Frostwisp
> Boop: Freeze an enemy creature. Merges with Iceling.
id: frostwisp
kind: creature
land: frost
level: 1
cost: 2
attack: 1
health: 3
keywords: 
tribe: spirit
merge_with: iceling
merges_into: glacial_wisp
effect: on_boop freeze who=chosen_enemy_creature

## Iceling
> Bubble. Level up: Give this creature Bubble. Merges with Frostwisp.
id: iceling
kind: creature
land: frost
level: 1
cost: 2
attack: 2
health: 3
keywords: bubble
tribe: spirit
merge_with: frostwisp
merges_into: glacial_wisp
effect: on_level_up give_keyword who=self keyword=bubble

## Snow Pup
> On play: Freeze the opposing creature. Merges with Frostfang.
id: snow_pup
kind: creature
land: frost
level: 1
cost: 2
attack: 2
health: 3
keywords: 
tribe: beast
merge_with: frostfang
merges_into: snowfang_alpha
effect: on_play freeze who=opposing

## Snowmite
> Boop: Freeze the opposing creature. Level up: Freeze the opposing creature.
id: snowmite
kind: creature
land: frost
level: 1
cost: 2
attack: 1
health: 3
keywords: 
tribe: beast
effect: on_boop freeze who=opposing
effect: on_level_up freeze who=opposing

## Frostfang
> First Strike. After this damages a creature, freeze it. Merges with Snow Pup.
id: frostfang
kind: creature
land: frost
level: 1
cost: 3
attack: 3
health: 3
keywords: first_strike
tribe: beast
merge_with: snow_pup
merges_into: snowfang_alpha
effect: after_damage freeze who=damaged_creature

## Glacier Tortoise
> Bubble. On play: Gain 3 armour.
id: glacier_tortoise
kind: creature
land: frost
level: 1
cost: 3
attack: 3
health: 6
keywords: bubble
tribe: beast
effect: on_play armour who=own_hero amount=3

## Ice Sage
> On play: Choose one: Freeze an enemy creature; or draw a card.
id: ice_sage
kind: creature
land: frost
level: 1
cost: 3
attack: 2
health: 4
keywords: 
tribe: spirit
effect: on_play freeze who=chosen_enemy_creature option=1
effect: on_play draw who=own_hero amount=1 option=2

## Snow Wolf
> Charge.
id: snow_wolf
kind: creature
land: frost
level: 1
cost: 3
attack: 3
health: 2
keywords: charge
tribe: beast

## Snowdrift Sage
> Spell Power +1. On play, if you're holding a Frostpeak card: Draw a card.
id: snowdrift_sage
kind: creature
land: frost
level: 1
cost: 3
attack: 2
health: 4
spell_power: 1
keywords: 
tribe: spirit
effect: on_play draw who=own_hero amount=1 need_cond=holding_land:3

## Rimewing
> On play: Hush the opposing creature. On play, if you control another Flyer: Draw a card.
id: rimewing
kind: creature
land: frost
level: 1
cost: 4
attack: 4
health: 4
keywords: 
tribe: flyer
effect: on_play hush who=opposing
effect: on_play draw who=own_hero amount=1 tribe=flyer need=1

## Glacier Shark
> On play, if you're holding a Frostpeak card: Freeze the opposing creature.
id: glacier_shark
kind: creature
land: frost
level: 2
cost: 5
attack: 5
health: 5
keywords: 
tribe: beast
effect: on_play freeze who=opposing need_cond=holding_land:3

## Blizzard Titan
> Bubble. Boop: Freeze all enemy creatures.
id: blizzard_titan
kind: creature
land: frost
level: 2
cost: 7
attack: 6
health: 8
keywords: bubble
tribe: beast
effect: on_boop freeze who=all_enemy_creatures

## Glacial Archmage
> Spell Power +1. On play: Your next 2 spells happen twice.
id: glacial_archmage
kind: creature
land: frost
level: 2
cost: 7
attack: 5
health: 7
spell_power: 1
keywords: 
tribe: spirit
legendary: yes
effect: on_play next_spell_twice who=own_hero amount=2

## Tundra Stomper
> Battle-hardened. Comes with a 2/3 Snow Pup follower.
id: tundra_stomper
kind: creature
land: frost
level: 2
cost: 7
attack: 6
health: 7
keywords: hardened
tribe: beast
follower: snow_pup

## Hailmother Ysra
> Start of your turn: Deal damage equal to this creature's ATK randomly split among enemies.
id: hailmother_ysra
kind: creature
land: frost
level: 2
cost: 8
attack: 5
health: 6
keywords: 
tribe: spirit
legendary: yes
effect: start_of_turn split_damage who=own_hero scale=self_atk

## Rimeback Stegosaur
> On play: Freeze all enemy creatures.
id: rimeback_stegosaur
kind: creature
land: frost
level: 2
cost: 9
attack: 8
health: 9
keywords: 
tribe: beast
effect: on_play freeze who=all_enemy_creatures

## Aurora Skywhale
> On play, if you have 10 or more max magic: Cast every Frostpeak spell you've cast this game again (random targets).
id: aurora_skywhale
kind: creature
land: frost
level: 2
cost: 10
attack: 7
health: 9
keywords: 
tribe: flyer
legendary: yes
effect: on_play replay_spells who=own_hero filter_land=frost need_cond=max_magic_at_least:10

## Frost Cairn
> The opposing creature has −1 ATK (minimum 0).
id: frost_cairn
kind: building
land: frost
cost: 2
effect: aura opposing_atk who=lane_creature amount=1

## Frost Spire
> The opposing creature has −1 ATK (minimum 0).
id: frost_spire
kind: building
land: frost
cost: 2
effect: aura opposing_atk who=opposing amount=1

## Ice Wall
> The creature in this lane takes 1 less damage from attacks and hit-back (minimum 1).
id: ice_wall
kind: building
land: frost
cost: 2
effect: aura lane_damage_taken who=lane_creature amount=1

## Frost Lookout
> End of your turn: Freeze the opposing creature.
id: frost_lookout
kind: building
land: frost
cost: 4
effect: end_of_turn freeze who=opposing

## Cold Snap
> Freeze a creature. Draw a card.
id: cold_snap
kind: spell
land: frost
cost: 1
effect: on_play freeze who=chosen_creature
effect: on_play draw who=own_hero amount=1

## Crack the Ice
> Destroy a frozen enemy creature.
id: crack_the_ice
kind: spell
land: frost
cost: 1
effect: on_play destroy who=chosen_frozen_enemy

## Icicle
> Freeze a creature. If it was already frozen, deal 4 damage to it instead.
id: icicle
kind: spell
land: frost
cost: 1
effect: on_play damage who=chosen_creature amount=4 cond=target_frozen
effect: on_play freeze who=same_target cond=target_not_frozen

## Rime Dart
> Deal 2 damage to an enemy creature and freeze it.
id: rime_dart
kind: spell
land: frost
cost: 1
effect: on_play damage who=chosen_enemy_creature amount=2
effect: on_play freeze who=same_target

## Snow Globe
> Dream Up a Frostpeak card.
id: snow_globe
kind: spell
land: frost
cost: 1
effect: on_play dream_up who=own_hero filter_land=frost

## Hoarfrost
> Draw a card. If you're holding a Frostpeak card: Draw a card.
id: hoarfrost
kind: spell
land: frost
cost: 2
effect: on_play draw who=own_hero amount=1
effect: on_play draw who=own_hero amount=1 need_cond=holding_land:3

## Ice Armor
> Give one of your creatures +0/+3 and give it Sturdy.
id: ice_armor
kind: spell
land: frost
cost: 2
effect: on_play buff who=chosen_own_creature amount2=3
effect: on_play give_keyword who=same_target keyword=sturdy

## Snowball
> Deal 1 damage to a creature, +1 for each spell you've cast this game.
id: snowball
kind: spell
land: frost
cost: 2
effect: on_play damage who=chosen_creature amount=1 scale=spells

## Avalanche
> Deal 3 damage to a creature and freeze it.
id: avalanche
kind: spell
land: frost
cost: 3
effect: on_play damage who=chosen_creature amount=3
effect: on_play freeze who=same_target

## Blizzard Echo
> Freeze all enemy creatures. If you've cast 3+ Frostpeak spells this game: Deal 2 damage to all enemy creatures.
id: blizzard_echo
kind: spell
land: frost
cost: 3
effect: on_play freeze who=all_enemy_creatures
effect: on_play damage who=all_enemy_creatures amount=2 need_cond=spells_of_land_at_least:3:3

## Memory Frost
> If your rival holds 5 or more cards: Remove the top 5 cards of your rival's deck. Draw a card.
id: memory_frost
kind: spell
land: frost
cost: 3
effect: on_play mill who=enemy_hero amount=5 need_cond=enemy_hand_at_least:5
effect: on_play draw who=own_hero amount=1

## Snowdrift Cache
> Deal 1 damage to all enemy creatures. Shuffle five Frost Shards into your deck.
id: snowdrift_cache
kind: spell
land: frost
cost: 3
effect: on_play damage who=all_enemy_creatures amount=1
effect: on_play shuffle_into_deck who=own_hero amount=5 card_id=frost_shard

## Whiteout
> Freeze all enemy creatures.
id: whiteout
kind: spell
land: frost
cost: 3
effect: on_play freeze who=all_enemy_creatures

## Snow Call
> Summon two 2/3 Icelings.
id: snow_call
kind: spell
land: frost
cost: 4
effect: on_play summon who=own_hero amount=2 card_id=iceling

## Snowmanify
> Turn a creature into a 1/1 Snowman with no abilities.
id: snowmanify
kind: spell
land: frost
cost: 4
effect: on_play transform who=chosen_creature card_id=snowman

## Snowstorm
> Field. Creatures not on Frostpeak have −1 ATK. Ember Flats give no home bonus.
id: snowstorm
kind: spell
land: frost
cost: 4
field: yes
effect: field_aura off_land_atk who=own_hero amount=-1 filter_land=frost
effect: field_aura no_quirk who=own_hero filter_land=ember

## Twin Tides
> Choose one: Freeze all enemy creatures; or gain 6 armour.
id: twin_tides
kind: spell
land: frost
cost: 4
effect: on_play freeze who=all_enemy_creatures option=1
effect: on_play armour who=own_hero amount=6 option=2

## Permafrost
> Deal 3 damage to all enemy creatures. Freeze all enemy creatures.
id: permafrost
kind: spell
land: frost
cost: 6
effect: on_play damage who=all_enemy_creatures amount=3
effect: on_play freeze who=all_enemy_creatures

## Eternal Winter
> Freeze all enemy creatures. Deal 3 damage to all enemy creatures.
id: eternal_winter
kind: spell
land: frost
cost: 8
legendary: yes
effect: on_play freeze who=all_enemy_creatures
effect: on_play damage who=all_enemy_creatures amount=3

## Snowman
id: snowman
kind: creature
land: frost
level: 1
cost: 1
attack: 1
health: 1
keywords: 
tribe: blob
collectible: no

## Glacial Wisp
> Merged form of Frostwisp + Iceling. Bubble. Boop: Freeze an enemy creature. Level up: Give this creature Bubble.
id: glacial_wisp
kind: creature
land: frost
level: 1
cost: 4
attack: 3
health: 5
keywords: bubble
tribe: spirit
collectible: no
effect: on_boop freeze who=chosen_enemy_creature
effect: on_level_up give_keyword who=self keyword=bubble

## Snowfang Alpha
> Merged form of Frostfang + Snow Pup. When merged: Freeze the opposing creature. After this damages a creature, freeze it.
id: snowfang_alpha
kind: creature
land: frost
level: 1
cost: 6
attack: 5
health: 5
keywords: 
tribe: beast
collectible: no
effect: on_play freeze who=opposing
effect: after_damage freeze who=damaged_creature

## Frost Shard
> When drawn: Deal 1 damage to all enemy creatures.
id: frost_shard
kind: spell
land: frost
cost: 0
collectible: no
deck_legal: no
effect: on_draw damage who=all_enemy_creatures amount=1

# Sunny Dunes

## Sand Scuttler
> Sturdy.
id: sand_scuttler
kind: creature
land: dunes
level: 1
cost: 1
attack: 2
health: 3
keywords: sturdy
tribe: blob

## Meerkeep
> Bask. Boop: Gain 1 armour.
id: meerkeep
kind: creature
land: dunes
level: 1
cost: 2
attack: 2
health: 3
keywords: bask
tribe: beast
effect: on_boop armour who=own_hero amount=1

## Sand Fox
> Dash.
id: sand_fox
kind: creature
land: dunes
level: 1
cost: 2
attack: 3
health: 2
keywords: dash
tribe: beast

## Sand Pickpocket
> On play: Copy a random card from your rival's hand or deck.
id: sand_pickpocket
kind: creature
land: dunes
level: 1
cost: 2
attack: 2
health: 3
keywords: 
tribe: blob
effect: on_play copy_rival who=own_hero amount=1

## Dune Bandit
> On play: Steal a random card from your rival's hand.
id: dune_bandit
kind: creature
land: dunes
level: 1
cost: 3
attack: 3
health: 4
keywords: 
tribe: spirit
effect: on_play steal_hand who=own_hero amount=1

## Dune Raptor
> First Strike. On play: Dream Up a Sunny Dunes card.
id: dune_raptor
kind: creature
land: dunes
level: 1
cost: 3
attack: 3
health: 3
keywords: first_strike
tribe: beast
effect: on_play dream_up who=own_hero filter_land=dunes

## Sun Scarab
> On play: Gain 2 armour.
id: sun_scarab
kind: creature
land: dunes
level: 1
cost: 3
attack: 3
health: 3
keywords: 
tribe: flyer
effect: on_play armour who=own_hero amount=2

## Grand Fence
> On play: Steal a random card from your rival's hand. This gets +1/+1 for each card you've stolen this game.
id: grand_fence
kind: creature
land: dunes
level: 1
cost: 4
attack: 3
health: 3
keywords: 
tribe: spirit
effect: on_play steal_hand who=own_hero amount=1
effect: on_play buff who=self scale=stolen

## Oasis Alpaca
> Bask. End of your turn: Heal your hero 2.
id: oasis_alpaca
kind: creature
land: dunes
level: 1
cost: 4
attack: 3
health: 5
keywords: bask
tribe: beast
effect: end_of_turn heal who=own_hero amount=2

## Sandwraith
> Hidden. Sturdy.
id: sandwraith
kind: creature
land: dunes
level: 1
cost: 4
attack: 4
health: 4
keywords: hidden, sturdy
tribe: spirit

## Bastion, the Last Wall
> Sturdy. On play: Gain 4 armour. Deal damage equal to your armour to an enemy creature.
id: bastion_last_wall
kind: creature
land: dunes
level: 2
cost: 6
attack: 3
health: 7
keywords: sturdy
tribe: beast
legendary: yes
effect: on_play armour who=own_hero amount=4
effect: on_play damage who=chosen_enemy_creature scale=armour

## Caravan Master
> Battle-hardened. Comes with a 3/2 Sand Fox follower.
id: caravan_master
kind: creature
land: dunes
level: 2
cost: 5
attack: 5
health: 6
keywords: hardened
tribe: beast
follower: sand_fox

## Lamp Djinn
> Spell Power +1. On play: Dream Up a spell.
id: lamp_djinn
kind: creature
land: dunes
level: 2
cost: 5
attack: 6
health: 7
spell_power: 1
keywords: 
tribe: spirit
effect: on_play dream_up who=own_hero filter_kind=spell

## Sandglider Sphinx
> On play: Take control of an enemy creature with 4 or less ATK.
id: sandglider_sphinx
kind: creature
land: dunes
level: 2
cost: 6
attack: 5
health: 5
keywords: 
tribe: flyer
legendary: yes
effect: on_play steal_creature who=chosen_enemy_creature amount=4

## Alpaking, Thief King
> On play: Steal the 2 most expensive cards in your rival's hand.
id: alpaking_thief_king
kind: creature
land: dunes
level: 2
cost: 7
attack: 6
health: 7
keywords: 
tribe: beast
legendary: yes
effect: on_play steal_hand who=own_hero amount=2 amount2=1

## Dune Leviathan
> Sturdy. On play: Steal 2 random cards from your rival's hand.
id: dune_leviathan
kind: creature
land: dunes
level: 2
cost: 9
attack: 6
health: 9
keywords: sturdy
tribe: beast
effect: on_play steal_hand who=own_hero amount=2

## Sun Obelisk
> The creature in this lane has Sturdy and +1 ATK.
id: sun_obelisk
kind: building
land: dunes
cost: 2
effect: aura lane_keyword who=lane_creature keyword=sturdy
effect: aura lane_atk who=lane_creature amount=1

## Sandstone Watchtower
> Start of your turn: Gain 3 armour.
id: sandstone_watchtower
kind: building
land: dunes
cost: 3
effect: start_of_turn armour who=own_hero amount=3

## Mirage
> Dream Up a creature.
id: mirage
kind: spell
land: dunes
cost: 1
effect: on_play dream_up who=own_hero filter_kind=creature

## Shield Bash
> Deal damage equal to your armour to an enemy creature.
id: shield_bash
kind: spell
land: dunes
cost: 1
effect: on_play damage who=chosen_enemy_creature scale=armour

## Swindle
> Copy 2 random cards from your rival's hand or deck.
id: swindle
kind: spell
land: dunes
cost: 3
effect: on_play copy_rival who=own_hero amount=2

## Buried Treasure
> Gain 2 armour. Shuffle five Sun Coins into your deck.
id: buried_treasure
kind: spell
land: dunes
cost: 2
effect: on_play armour who=own_hero amount=2
effect: on_play shuffle_into_deck who=own_hero amount=5 card_id=sun_coin

## Fork in the Path
> Choose one: Deal 3 damage to an enemy creature; or draw 2 cards.
id: fork_in_the_path
kind: spell
land: dunes
cost: 2
effect: on_play damage who=chosen_enemy_creature amount=3 option=1
effect: on_play draw who=own_hero amount=2 option=2

## Hex of the Dunes
> Shuffle five Cursed Coins into your rival's deck.
id: hex_of_the_dunes
kind: spell
land: dunes
cost: 2
effect: on_play shuffle_into_deck who=enemy_hero amount=5 card_id=cursed_coin

## Sun Shield
> Give one of your creatures +2/+2 and give it Sturdy.
id: sun_shield
kind: spell
land: dunes
cost: 2
effect: on_play buff who=chosen_own_creature amount=2 amount2=2
effect: on_play give_keyword who=same_target keyword=sturdy

## Heatwave
> Field. End of each turn: Deal 1 damage to every creature that isn't at home.
id: heatwave
kind: spell
land: dunes
cost: 3
field: yes
effect: field_end damage who=all_away_creatures amount=1

## Lure of Gold
> Take control of an enemy creature with 2 or less ATK.
id: lure_of_gold
kind: spell
land: dunes
cost: 3
effect: on_play steal_creature who=chosen_enemy_creature amount=2

## Swallowing Sands
> If you control 3 or more creatures: Remove the top 5 cards of your rival's deck. Gain 3 armour.
id: swallowing_sands
kind: spell
land: dunes
cost: 3
effect: on_play mill who=enemy_hero amount=5 need_cond=own_creatures_at_least:3
effect: on_play armour who=own_hero amount=3

## Grand Heist
> Steal 2 random cards from your rival's hand.
id: grand_heist
kind: spell
land: dunes
cost: 4
effect: on_play steal_hand who=own_hero amount=2

## Sandstorm
> Deal 5 damage to every creature that isn't at home.
id: sandstorm
kind: spell
land: dunes
cost: 4
effect: on_play damage who=all_away_creatures amount=5

## Mirage Army
> Summon three 2/3 Sand Scuttlers.
id: mirage_army
kind: spell
land: dunes
cost: 5
effect: on_play summon who=own_hero amount=3 card_id=sand_scuttler

## Hand of the Sun King
> Take control of all enemy creatures with 3 or less ATK.
id: hand_of_the_sun_king
kind: spell
land: dunes
cost: 7
legendary: yes
effect: on_play steal_creature who=all_enemy_creatures amount=3

## Cursed Coin
> When drawn: Deal 2 damage to your hero.
id: cursed_coin
kind: spell
land: dunes
cost: 0
collectible: no
deck_legal: no
curse: yes
effect: on_draw damage who=own_hero amount=2

## Sun Coin
> When drawn: Gain 2 armour.
id: sun_coin
kind: spell
land: dunes
cost: 0
collectible: no
deck_legal: no
effect: on_draw armour who=own_hero amount=2

# Neutral

## Moon Guppy
> On play: Gain 1 max magic.
id: moon_guppy
kind: creature
land: neutral
level: 1
cost: 1
attack: 1
health: 2
keywords: 
tribe: blob
effect: on_play grow_magic who=own_hero amount=1

## Dusk Wasp
> Charge. Last Breath: Deal 2 damage randomly split among enemies.
id: dusk_wasp
kind: creature
land: neutral
level: 1
cost: 2
attack: 2
health: 1
keywords: charge
tribe: flyer
effect: on_destroyed split_damage who=own_hero amount=2

## Shadow Peddler
> On play: Dark Gift (Dream Up a creature: each choice shows its own bonus).
id: shadow_peddler
kind: creature
land: neutral
level: 1
cost: 2
attack: 2
health: 3
keywords: 
tribe: spirit
effect: on_play dream_up who=own_hero gift=yes

## Bloodbow Ranger
> First Strike. On play: Drain 2 from the opposing creature.
id: bloodbow_ranger
kind: creature
land: neutral
level: 1
cost: 3
attack: 4
health: 2
keywords: first_strike
tribe: spirit
effect: on_play drain who=opposing amount=2

## Herald of the Sleeper
> On play, if The Sleeper Beneath started in your deck: Give this creature +2/+2 and give it Guard.
id: herald_of_the_sleeper
kind: creature
land: neutral
level: 1
cost: 3
attack: 2
health: 3
keywords: 
tribe: blob
effect: on_play buff who=self amount=2 amount2=2 need_cond=started_with:sleeper_beneath
effect: on_play give_keyword who=same_target keyword=guard need_cond=started_with:sleeper_beneath

## Moonlit Stalker
> Hidden. Last Breath: Dark Gift (Dream Up a creature: each choice shows its own bonus).
id: moonlit_stalker
kind: creature
land: neutral
level: 1
cost: 4
attack: 4
health: 3
keywords: hidden
tribe: spirit
effect: on_destroyed dream_up who=own_hero gift=yes

## Shiba Shepherd
> Battle-hardened. Comes with a 2/2 Cotton Puff follower.
id: shiba_shepherd
kind: creature
land: neutral
level: 1
cost: 4
attack: 3
health: 4
keywords: hardened
tribe: beast
follower: cotton_puff

## Mawra, the Grave Glutton
> Whenever a creature dies, double the ATK and HP of this creature.
id: mawra_grave_glutton
kind: creature
land: neutral
level: 2
cost: 5
attack: 1
health: 1
keywords: 
tribe: beast
legendary: yes
effect: on_any_death double_stats who=self

## Gluttonous Dreamer
> On play, if your deck started with 40 cards: Give the creatures in your hand +2/+2. Draw 2 cards.
id: gluttonous_dreamer
kind: creature
land: neutral
level: 1
cost: 6
attack: 6
health: 6
keywords: 
tribe: beast
legendary: yes
allows_40: yes
effect: on_play buff_hand who=own_hero amount=2 amount2=2 need_cond=start_40
effect: on_play draw who=own_hero amount=2 need_cond=start_40

## Nocturna, Velvet Queen
> On play: Drain 3 from all enemy creatures.
id: nocturna_velvet_queen
kind: creature
land: neutral
level: 2
cost: 7
attack: 3
health: 1
keywords: 
tribe: flyer
legendary: yes
effect: on_play drain who=all_enemy_creatures amount=3

## The Sleeper Beneath
> Charge. Costs 1 less for each creature that died this game.
id: sleeper_beneath
kind: creature
land: neutral
level: 1
cost: 12
attack: 12
health: 12
keywords: charge
tribe: flyer
legendary: yes
effect: in_hand cost_per_death who=own_hero amount=1

## Night Market
> Dark Gift (Dream Up a creature: each choice shows its own bonus).
id: night_market
kind: spell
land: neutral
cost: 0
effect: on_play dream_up who=own_hero gift=yes

## Star Shard
> Gain 1 magic.
id: star_shard
kind: spell
land: neutral
cost: 0
deck_legal: no
effect: on_play gain_magic who=own_hero amount=1

## Lullaby
> Hush an enemy creature. Draw a card.
id: lullaby
kind: spell
land: neutral
cost: 1
effect: on_play hush who=chosen_enemy_creature
effect: on_play draw who=own_hero amount=1

## Shooting Stars
> Deal 4 damage randomly split among enemies.
id: shooting_stars
kind: spell
land: neutral
cost: 2
effect: on_play split_damage who=own_hero amount=4

## Bad Dream
> Shuffle five Nightmares into your rival's deck. Draw a card.
id: bad_dream
kind: spell
land: neutral
cost: 3
effect: on_play shuffle_into_deck who=enemy_hero amount=5 card_id=nightmare
effect: on_play draw who=own_hero amount=1

## Twin Guardians
> Summon two 1/5 Mossbacks.
id: twin_guardians
kind: spell
land: neutral
cost: 3
effect: on_play summon who=own_hero amount=2 card_id=mossback

## Dark Moon
> Choose left or right: every creature moves to the next occupied land around the board. Crossing sides changes owner.
id: dark_moon
kind: spell
land: neutral
cost: 4
legendary: yes
effect: on_play dark_moon who=own_hero

## Last Stand
> Gain 3 armour, +1 for each time your hero took damage this game.
id: last_stand
kind: spell
land: neutral
cost: 4
effect: on_play armour who=own_hero amount=3 scale=hero_hits

## Moonwell
> Gain 2 max magic.
id: moonwell
kind: spell
land: neutral
cost: 4
effect: on_play grow_magic who=own_hero amount=2

## Moon Elixir
> Double the ATK and HP of one of your creatures.
id: moon_elixir
kind: spell
land: neutral
cost: 5
effect: on_play double_stats who=chosen_own_creature

## Eclipse
> Drain 2 from all enemy creatures. Draw 2 cards.
id: eclipse
kind: spell
land: neutral
cost: 6
legendary: yes
effect: on_play drain who=all_enemy_creatures amount=2
effect: on_play draw who=own_hero amount=2

## Nightmare
> When drawn: Deal 3 damage to your hero. Draw a card.
id: nightmare
kind: spell
land: neutral
cost: 0
collectible: no
deck_legal: no
curse: yes
effect: on_draw damage who=own_hero amount=3
effect: on_draw draw who=own_hero amount=1

## Wane Left
> Every creature moves to the next occupied land on its left, around the board.
id: moon_left
kind: spell
land: neutral
cost: 0
collectible: no
deck_legal: no
note: Every creature moves to the next occupied land on its left, around the board.

## Wax Right
> Every creature moves to the next occupied land on its right, around the board.
id: moon_right
kind: spell
land: neutral
cost: 0
collectible: no
deck_legal: no
note: Every creature moves to the next occupied land on its right, around the board.
