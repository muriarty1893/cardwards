class_name Keywords
extends RefCounted
## Names and one-line rules of the keywords and card mechanics (spec section 4).

## Printed order on cards.
const ORDER: Array[StringName] = [&"guard", &"bubble", &"dash", &"venom", &"leech", &"flurry", &"hidden", &"second_wind", &"sturdy", &"bask", &"hardened", &"charge", &"first_strike"]

const NAMES: Dictionary = {
	&"guard": "Guard", &"bubble": "Bubble", &"dash": "Dash", &"venom": "Venom",
	&"leech": "Leech", &"flurry": "Flurry", &"hidden": "Hidden", &"second_wind": "Second Wind",
	&"hush": "Hush", &"dream_up": "Dream Up", &"combo": "Combo", &"spell_power": "Spell Power",
	&"field": "Field", &"armour": "Armour", &"level_up": "Level up", &"sturdy": "Sturdy", &"bask": "Bask", &"hardened": "Battle-hardened", &"charge": "Charge", &"first_strike": "First Strike", &"choose_one": "Choose one",
	&"last_breath": "Last Breath", &"drain": "Drain", &"scaling": "Grows", &"curse": "Curse", &"dark_gift": "Dark Gift", &"echo": "Echo", &"follower": "Follower", &"when_drawn": "When drawn",
}

const RULES: Dictionary = {
	&"guard": "Enemies must attack a Guard before your other creatures or your hero.",
	&"bubble": "Blocks the next damage it would take, then pops.",
	&"dash": "Can attack enemy creatures on the turn it is played.",
	&"venom": "Destroys any creature it damages.",
	&"leech": "Damage it deals also heals your hero.",
	&"flurry": "Can attack twice each turn.",
	&"hidden": "Can't be attacked or targeted by enemies until it attacks or boops.",
	&"second_wind": "The first time it is destroyed, it comes back with 1 HP.",
	&"hush": "Removes a creature's keywords, abilities and stat changes, and unfreezes it.",
	&"dream_up": "Choose one of 3 random cards to add to your hand.",
	&"combo": "Only happens if you already played another card this turn.",
	&"spell_power": "Your spells deal that much extra damage.",
	&"field": "Stays in play for both players until another field replaces it.",
	&"armour": "Soaks damage to your hero before its HP does.",
	&"sturdy": "Takes 1 less damage from every hit.",
	&"bask": "At the end of your turn, if it didn't attack, it gets +1/+1.",
	&"hardened": "Each time it attacks and survives, it gets +1/+1.",
	&"charge": "Can attack anything, even the enemy hero, on the turn it is played.",
	&"first_strike": "When it attacks, it hits first: if that destroys the defender, it takes no hit back.",
	&"choose_one": "When you play it, pick one of its two effects.",
	&"last_breath": "Happens when this creature dies (not if it's Hushed).",
	&"drain": "Deals the damage, and this creature gains that much HP (a spell or building heals your hero instead). An empty lane drains the enemy hero.",
	&"scaling": "The number grows during the game. The card in your hand shows what it is right now.",
	&"curse": "A bad card made for the rival. Some go off when drawn.",
	&"when_drawn": "Casts itself the moment it is drawn, then you draw another card in its place.",
	&"dark_gift": "Choose one of 3 random creatures, each showing a different bonus; you keep it with its bonus.",
	&"follower": "Shares its leader's land. It fights and can be hit on its own, and takes over the land if its leader falls.",
	&"echo": "While this is in play, your creatures' and buildings' on-play effects happen twice.",
	&"level_up": "A creature gains XP for each attack it survives (+1 more for a kill): Lv 2 at 2 XP, Lv 3 at 4 XP, +1/+1 each.",
}
