import csv
import matplotlib.pyplot as plt
from collections import defaultdict

# Clash Royale card elixir costs
CARD_ELIXIR = {
    "Goblin Barrel": 3, "Rascals": 5, "Dart Goblin": 3, "The Log": 2, "Princess": 3,
    "Vines": 2, "Electro Spirit": 2, "Knight": 3, "Cannon": 3, "Musketeer": 4,
    "Ice Golem": 2, "Hog Rider": 4, "Fireball": 4, "Ice Spirit": 1, "Skeletons": 1,
    "Goblin Drill": 4, "Rocket": 6, "P.E.K.K.A": 7, "Rage": 2, "Inferno Tower": 5,
    "Royal Delivery": 4, "Tesla": 4, "Minion Horde": 5, "Arrows": 3, "Sparky": 6,
    "Clone": 3, "Skeleton Army": 3, "Giant Skeleton": 6, "Golem": 8, "Baby Dragon": 4,
    "Electro Wizard": 4, "Furnace": 4, "Suspicious Bush": 3, "Mega Knight": 8,
    "Wall Breakers": 2, "Archer Queen": 5, "Prince": 5, "Bandit": 3, "Goblin Gang": 3,
    "Bats": 2, "Inferno Dragon": 4, "Valkyrie": 4, "Balloon": 5, "Tombstone": 3,
    "Lava Hound": 7, "Lightning": 6, "Poison": 4, "Night Witch": 4, "Royal Giant": 6,
    "Lumberjack": 4, "Firecracker": 3, "Barbarian Barrel": 4, "Ice Wizard": 3,
    "Tornado": 1, "Golden Knight": 4, "Elite Barbarians": 5, "Minions": 3,
    "Mother Witch": 4, "Mini P.E.K.K.A": 3, "Archers": 3, "Witch": 5, "Skeleton King": 4,
    "Guards": 3, "Mega Minion": 3, "Goblin Demolisher": 4, "Furnace": 4,
    "Mighty Miner": 3, "Goblin Gang": 3, "Skeleton Barrel": 2, "Archer": 3,
    "Barbarian": 5, "Barbarian Hut": 7, "X-Bow": 6, "Monk": 4, "Executioner": 5,
}

def parse_cards_from_csv(csv_file):
    """Extract all cards and their frequencies from the CSV file."""
    card_frequency = defaultdict(int)
    total_decks = 0

    with open(csv_file, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            total_decks += int(row['frequency'])
            cards = [card.strip() for card in row['deck'].split('|')]
            for card in cards:
                card_frequency[card] += int(row['frequency'])

    return card_frequency, total_decks

def create_card_frequency_graph():
    """Create a scatter plot of cards with elixir cost vs usage percentage."""
    card_frequency, total_decks = parse_cards_from_csv('top_100_decks.csv')

    # Convert to elixir and usage percentage
    elixir_values = []
    usage_percentages = []
    card_names = []

    for card, frequency in sorted(card_frequency.items(), key=lambda x: x[1], reverse=True):
        if card in CARD_ELIXIR:
            elixir = CARD_ELIXIR[card]
            usage_percent = (frequency / total_decks) * 100

            elixir_values.append(elixir)
            usage_percentages.append(usage_percent)
            card_names.append(card)

    # Create the scatter plot with dark theme
    fig, ax = plt.subplots(figsize=(14, 8), facecolor='#1a1a1a')
    ax.set_facecolor('#0d0d0d')
    
    scatter = ax.scatter(elixir_values, usage_percentages, s=150, alpha=0.75, 
                         c=usage_percentages, cmap='Greens', edgecolors='#39ff14', linewidth=1.5)

    # Add labels for top cards
    for i, card in enumerate(card_names[:12]):  # Label top 12 cards
        ax.annotate(card, (elixir_values[i], usage_percentages[i]),
                    xytext=(7, 7), textcoords='offset points', fontsize=9,
                    color='#39ff14', fontweight='bold',
                    bbox=dict(boxstyle='round,pad=0.3', facecolor='#1a1a1a', edgecolor='#39ff14', alpha=0.7))

    ax.set_xlabel('Card Elixir Cost', fontsize=13, color='#39ff14', fontweight='bold')
    ax.set_ylabel('Usage % (all decks)', fontsize=13, color='#39ff14', fontweight='bold')
    ax.set_title('Clash Royale Card Usage by Elixir Cost', fontsize=16, fontweight='bold', color='#39ff14', pad=20)
    
    # Style the grid
    ax.grid(True, alpha=0.2, color='#39ff14', linestyle='--', linewidth=0.5)
    
    # Style the axes and center the y-axis
    ax.spines['left'].set_position('center')
    ax.spines['bottom'].set_color('#39ff14')
    ax.spines['left'].set_color('#39ff14')
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.tick_params(colors='#39ff14', labelsize=11)
    
    # Add colorbar
    cbar = plt.colorbar(scatter, ax=ax, label='Usage %')
    cbar.set_label('Usage %', color='#39ff14', fontweight='bold')
    cbar.ax.tick_params(colors='#39ff14')
    
    plt.tight_layout()
    plt.savefig('card_frequency_graph.png', dpi=300, bbox_inches='tight', facecolor='#1a1a1a')
    print("Graph saved as 'card_frequency_graph.png'")
    plt.close()

    # Print statistics
    print(f"\nTotal decks analyzed: {total_decks}")
    print(f"Unique cards found: {len(card_names)}\n")
    print("Top 10 most used cards:")
    for i in range(10):
        print(f"  {i+1}. {card_names[i]} (Elixir: {elixir_values[i]}, Usage: {usage_percentages[i]:.2f}%)")

if __name__ == "__main__":
    create_card_frequency_graph()
