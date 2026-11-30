class_name EffectData
extends Resource
## One step of a card's ability (spec 5.1): when it runs, what it does, how much, and to whom.

## on_play, on_boop, on_destroyed, after_damage, on_hurt (this took damage), start_of_turn, end_of_turn, aura, on_level_up;
## field spells: field_aura, field_start, field_end
@export var when: StringName = &""
@export var op: StringName = &""
@export var amount: int = 0
## Second number (HP for buff).
@export var amount2: int = 0
@export var who: StringName = &"own_hero"
## For give_keyword and lane_keyword.
@export var keyword: StringName = &""
## Dream Up filters: CardData.Kind / CardData.Land, or -1 for any.
@export var filter_kind: int = -1
@export var filter_land: int = -1
## Runs only if its owner already played another card this turn.
@export var combo: bool = false
## Per target: &"target_frozen" / &"target_not_frozen" (checked when the step runs), &"" always.
@export var cond: StringName = &""
## The card a transform turns its target into.
@export var card_id: StringName = &""
## Runs only if its owner controls at least `need` other creatures of `tribe`.
@export var tribe: StringName = &""
@export var need: int = 0
## Dream Up: a Dark Gift (each offered creature carries a different Gifts bonus).
@export var gift: bool = false
## Runs only if Conditions.ok(owner, need_cond): "name" or "name:arg[:arg]".
@export var need_cond: StringName = &""
## Scaling (Scaling.value): the step's amount grows by `scale_per` for each point of this count,
## e.g. &"hero_hits" (times your hero took damage this game) or &"armour". Empty: no scaling.
@export var scale: StringName = &""
@export var scale_per: int = 1
## Choose One: 0 = always runs; 1 or 2 = runs only when the player picked that option on play.
@export var option: int = 0
## For each: the step runs once per point of this count (Scaling.value), e.g. &"all_creatures"
## ("for each other creature on the board"). Empty: runs once.
@export var repeat: StringName = &""
