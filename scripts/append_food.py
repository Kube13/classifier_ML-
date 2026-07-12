#!/usr/bin/env python3
from pathlib import Path

p = Path(__file__).resolve().parents[1] / 'data' / 'processed' / 'posts_en.csv'
if not p.exists():
    raise SystemExit(f'File not found: {p}')

new_lines = [
"Tried a new spicy noodle recipe tonight.,Food,synthetic\n",
"Made a creamy mushroom pasta that turned out great.,Food,synthetic\n",
"Baked a sheet of cinnamon rolls and they disappeared.,Food,synthetic\n",
"Grilled shrimp skewers with garlic butter for dinner.,Food,synthetic\n",
"Whipped up a mango smoothie that hit the spot.,Food,synthetic\n",
"Perfected my pancake flip this morning.,Food,synthetic\n",
"Cooked a hearty lentil soup for chilly weather.,Food,synthetic\n",
"Made homemade kimchi and it smells amazing.,Food,synthetic\n",
"Tried a vegan burger that actually tasted good.,Food,synthetic\n",
"Roasted vegetables with rosemary and sea salt.,Food,synthetic\n",
"Baked a rustic loaf of sourdough today.,Food,synthetic\n",
"Made a tangy lemon tart for dessert.,Food,synthetic\n",
"Tried a new taco place and loved the salsa.,Food,synthetic\n",
"Stir-fried veggies with tofu for a quick meal.,Food,synthetic\n",
"Whipped up a garlic butter corn on the cob.,Food,synthetic\n",
"Made a refreshing cucumber salad for lunch.,Food,synthetic\n",
"Experimented with a spicy peanut sauce recipe.,Food,synthetic\n",
"Slow-cooked beef stew all afternoon.,Food,synthetic\n",
"Fried rice experiment turned into a keeper.,Food,synthetic\n",
"Baked a tray of cheesy garlic bread.,Food,synthetic\n",
"Tried fermenting my own yogurt for the first time.,Food,synthetic\n",
"Cooked a simple miso soup and it was comforting.,Food,synthetic\n",
"Made a batch of energy balls for snacks.,Food,synthetic\n",
"Grilled halloumi with lemon is a new favorite.,Food,synthetic\n",
"Prepared a colorful Buddha bowl for dinner.,Food,synthetic\n",
"Made an easy avocado toast with chili flakes.,Food,synthetic\n",
"Tried a new curry recipe with coconut milk.,Food,synthetic\n",
"Baked salmon fillets with honey glaze.,Food,synthetic\n",
"Made a giant pot of chili for the week.,Food,synthetic\n",
"Experimented with homemade gnocchi.,Food,synthetic\n",
"Tried a smoky barbecue pulled jackfruit sandwich.,Food,synthetic\n",
"Sautéed mushrooms with thyme and butter.,Food,synthetic\n",
"Made a big batch of tomato sauce to freeze.,Food,synthetic\n",
"Cooked crispy tofu with a sticky glaze.,Food,synthetic\n",
"Baked sweet potato wedges with paprika.,Food,synthetic\n",
"Made a lemon herb roasted chicken for Sunday.,Food,synthetic\n",
"Mixed a bowl of fresh fruit with mint.,Food,synthetic\n",
"Whipped up a quick ramen with boiled egg.,Food,synthetic\n",
"Made a decadent chocolate mousse for guests.,Food,synthetic\n",
"Tried a breakfast burrito with homemade salsa.,Food,synthetic\n",
"Baked apple crisp with oats and cinnamon.,Food,synthetic\n",
"Prepared a fresh caprese salad with basil.,Food,synthetic\n",
"Made a creamy risotto with parmesan.,Food,synthetic\n",
"Tried carbonara and nailed the sauce.,Food,synthetic\n",
"Grilled peaches with honey and yogurt.,Food,synthetic\n",
"Made a spicy kimchi fried rice that warmed me up.,Food,synthetic\n",
"Tried a savory Dutch baby pancake for brunch.,Food,synthetic\n",
"Baked a batch of lemon poppy seed muffins.,Food,synthetic\n",
"Roasted garlic and spread it on toast.,Food,synthetic\n",
"Seared scallops with a citrus drizzle.,Food,synthetic\n",
]

with p.open('a', encoding='utf-8') as f:
    f.writelines(new_lines)

print(f"Appended {len(new_lines)} Food rows to {p}")
