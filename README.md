# Dream Isles

**A cosy 3D card battler played on a little tabletop board.** Pick a deck, fill your four lanes with
mushroom critters, lava beasts, candy blobs and frost spirits, and knock your rival's hero from 40
down to 0.

> *I did it for me, I liked it.*

![A match on a Volcano field](docs/screenshots/volcano.jpg)

## Play

- **In your browser:** [dream-isles.vercel.app](https://dream-isles.vercel.app). Nothing to install.
- **On Windows:** download `DreamIsles.exe` from the
  [latest release](https://github.com/muriarty1893/cardwards/releases/latest) and double-click it.

Play against the computer (Easy, Medium or Hard), or online against a friend.

![The main menu](docs/screenshots/menu.jpg)

## How a match goes

You and your rival sit across a board with four lanes each. At the start you can throw back any of
your opening cards and draw new ones. Every turn you get a bit more magic to spend (up to 10, and
some cards push it as high as 15), draw a card and then do whatever you like, in any order:

- **Play creatures** into empty lanes. Each lane holds one creature.
- **Play buildings** behind them to boost the creature in that lane.
- **Cast spells** to deal damage, heal, freeze, draw cards and more.
- **Attack** with creatures that have been on the board since the start of your turn. Hit an enemy
  creature (it hits back) or go straight for the rival's hero.
- **Boop** instead of attacking, to trigger a creature's special trick.

The first hero to hit 0 loses.

### Timing matters

Every attack has a bar to tap. Hit the green zone and you land a **critical hit**; miss it and the
blow only glances. When the rival attacks one of your creatures, you get a bar too: tap it in time
to **block** and halve the damage.

![The block bar during the rival's attack](docs/screenshots/block.jpg)

### Creatures grow

Every creature has its own animated 3D model. It charges across the board to hit its target, and
when it attacks and survives it gains experience. At level 2 and level 3 it gets stronger, bigger
and a little shinier. Keep your favourites alive!

## The five lands

Every lane starts as an empty meadow. The first creature or building you put there turns it into
its own land, and the ground changes right in front of you. A creature standing on its own land is
**at home** and gets a bonus:

| Land | At home | Style |
|---|---|---|
| 🍄 **Mushroom Forest** | Heals 2 at the start of your turn | Sturdy, lots of healing |
| 🔥 **Ember Flats** | +1 attack | Fast and aggressive |
| 🍬 **Candy Hills** | +1 attack and +1 health | Tricky, draws lots of cards |
| ❄️ **Frostpeak** | Takes 1 less damage | Freezes and locks the board |
| ☀️ **Sunny Dunes** | Your hero gains armour each turn | Tough and patient |

Bigger creatures (cost 5 and up) need two lanes of their land before you can play them, so claim
ground early. Your hand holds up to 10 cards.

Spells react with the land they land on: fire on ice **melts** it, fire in the forest starts a
**wildfire**, fire on candy leaves a creature stuck in **caramel**, and more.

![A Sunny Dunes lane under a Heatwave](docs/screenshots/heatwave.jpg)

## Fields and weather

Some spells change the whole board. **Volcano**, **Snowstorm**, **Spore Bloom**, **Sugar Rain** and
**Heatwave** tint the room, bring weather over the table, put a toy prop next to the board and
change the rules for both players until someone plays another field.

![A Snowstorm over the board](docs/screenshots/snowstorm.jpg)

## Tribes and keywords

Every creature belongs to a tribe: **Beast**, **Flyer**, **Blob**, **Sprout** or **Spirit**. Put
two or more of the same tribe on the board and the whole tribe gets a bonus. Beasts hit harder,
Flyers hit the hero harder, Blobs get tougher, Sprouts heal your hero and Spirits power up your
spells.

Creatures also carry keywords such as **Guard** (enemies must attack it first), **Bubble** (blocks
the next hit), **Venom**, **Leech**, **Flurry** (attacks twice), **Hidden**, **Second Wind**,
**Sturdy**, **Bask**, **Battle-hardened** (+1/+1 for every attack it survives), **Charge** (can
attack anything, even the hero, the turn it is played) and **First Strike** (hits first when it
attacks: if that kills the defender, it takes no damage back). Hover over any
card or creature to read exactly what it does.

![A card enlarged on hover](docs/screenshots/card-zoom.jpg)

Some cards let you **Dream Up** a card: three choices rise up in front of you and you pick one to
keep. **Choose one** cards show their two options as two cards when you play them, and you pick
which one happens.

### Legends and grudges

Legendary cards (one of each per deck, marked with a crown) do something big. Some cards **Drain**
the enemy across from them, taking its health for themselves. Others **grow** as the game goes on:
a bolt that hits harder for every time your hero has been hurt, a shield bash that hits as hard as
your armour, a glutton that doubles every time a creature dies. A growing card in your hand shows
its number right now in a gold badge.

## Dark Moon

The newest cards bring some mischief:

- **Packs:** some leaders arrive with a little follower in the same lane. It fights on its own and
  takes over the lane if its leader falls.
- **Dark Moon:** turn the whole board left or right. Every creature moves to the next land around
  the table, and one that crosses to the other side changes owner.
- **Thieves** steal cards from the rival's hand, or even a creature off their board.
- **Curses** are bad cards you slip into the rival's hand or deck. Some go off the moment they're
  drawn.
- **Dark Gift:** pick one of three creatures, each offered with a different bonus.
- **Last Breath** effects happen when a creature dies, and **Echo** makes your on-play effects
  happen twice.
- **Caches** shuffle five cards into your own deck that cast themselves as soon as you draw them.
- **Mill** cards throw the top cards of the rival's deck away, **mirror** cards copy a creature
  into your hand or onto your side of the board, and some spells happen **once for every creature**
  on the board.

![Choosing which way to turn the Dark Moon](docs/screenshots/dark-moon.jpg)

## Decks

Six ready-made decks, each mixing two lands:

- **Grove Guard** (Mushroom Forest + Frostpeak): outlast them with healing.
- **Blaze Rush** (Ember Flats + Candy Hills): burn fast, hit hard.
- **Sugar Storm** (Candy Hills + Mushroom Forest): draw, trick, overwhelm.
- **Deep Freeze** (Frostpeak + Ember Flats): lock the board down.
- **Sun Fortress** (Sunny Dunes + Mushroom Forest): stand firm and grow in the sun.
- **Moonlit Bandits** (Sunny Dunes + Ember Flats): steal their best cards and turn the Dark Moon.

Or open **Decks** and build your own 30-card deck from over 200 cards (one copy of each
legendary; a few cards let a deck hold 40).

![The deck builder](docs/screenshots/deck-builder.jpg)

## Changing the cards

Every card lives in one text file, [data/cards.md](data/cards.md). Open it in any editor, change a
card's name, cost, attack, health, keywords or abilities, save it, and start the game: your changes
are in. Each card is a `## Name` heading followed by lines like these:

```
## Bog Biter
> On play: Drain 1 from the opposing creature.
id: bog_biter
kind: creature
land: mushroom
cost: 2
attack: 2
health: 2
keywords: guard, venom
tribe: beast
effect: on_play drain who=opposing amount=1
```

- Rename a card by editing its heading. Leave `id:` alone: art, models and decks find cards by it.
- The top of the file lists every field, keyword and tribe, plus the effect words in use. Copying
  an `effect:` line from a similar card is the easiest way to get a new ability right.
- Building blocks for new abilities (each explained at the top of the file, with a card using it):
  `option=1` / `option=2` for **Choose one**, `repeat=all_creatures` to do something **for each
  creature** on the board, `mill` to remove cards from a deck, `copy_to_hand` and `clone` for
  copies, and `need_cond=...` for **"if ..."** conditions, e.g.
  `effect: on_play mill who=enemy_hero amount=5 need_cond=enemy_hand_at_least:5`.
- The `>` line is the rules text the game shows. To refresh it after editing effects (this also
  checks the file for mistakes), run from the project folder:

  ```powershell
  ~/tools/godot/Godot_v4.7.2-stable_win64_console.exe --headless --path . --script res://tools/cards_md.gd
  ```

- A section with a new `id:` is a new card. Deleting a section doesn't delete the card; it goes back
  to its built-in version.
- Online, both players need the same card file: the game won't start a match between different
  card lists.

## Playing with friends

Press **PLAY ONLINE**, then:

- **Quick Match** to play whoever else is looking for a game,
- **Host Room** to get a short code like `FROG-42` to send to a friend, or
- **Join Room** to type in a friend's code.

The browser version and the Windows version can play each other. If you drop out, the game offers to
put you back into your match.

![Victory!](docs/screenshots/victory.jpg)

## If Windows blocks the game

The game isn't signed, so Windows may stop it the first time:

- **"Windows protected your PC"**: click **More info**, then **Run anyway**.
- **Smart App Control / "unidentified author"**: there's no Run anyway button. Open Start, search
  **Smart App Control**, set it to **Off**, then run the game again. Or just play in the browser.
