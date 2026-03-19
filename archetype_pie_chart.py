import csv
import matplotlib.pyplot as plt

def create_archetype_pie_chart():
    """Create a pie chart of archetype distribution."""
    archetype_counts = {}
    valid_archetypes = {'CYCLE', 'SIEGE', 'CONTROL', 'BEATDOWN', 'BRIDGESPAM', 'BAIT', 'SPLIT'}
    
    with open('archetypes.csv', 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('card'):  # Skip header
                # Split from the right to get the last word (archetype)
                parts = line.rsplit(None, 1)  # Split on whitespace from the right
                if len(parts) == 2:
                    card, archetype = parts
                    archetype = archetype.strip()
                    if archetype in valid_archetypes:
                        if archetype in archetype_counts:
                            archetype_counts[archetype] += 1
                        else:
                            archetype_counts[archetype] = 1
    
    # Color palette - green shades with some variety
    colors = ['#39ff14', '#2edd0f', '#23c00a', '#1aa305', '#118600', '#086900', '#0a4d0a']
    
    # Create pie chart
    fig, ax = plt.subplots(figsize=(12, 8), facecolor='#1a1a1a')
    
    archetypes = list(archetype_counts.keys())
    counts = list(archetype_counts.values())
    
    wedges, texts, autotexts = ax.pie(counts, labels=archetypes, autopct='%1.1f%%',
                                        colors=colors, startangle=90,
                                        textprops={'color': '#39ff14', 'fontweight': 'bold', 'fontsize': 11})
    
    # Enhance text styling
    for text in texts:
        text.set_fontsize(12)
        text.set_fontweight('bold')
        text.set_color('#39ff14')
    
    for autotext in autotexts:
        autotext.set_color('#1a1a1a')
        autotext.set_fontsize(10)
        autotext.set_fontweight('bold')
    
    ax.set_title('Clash Royale Card Archetypes Distribution', fontsize=16, fontweight='bold', 
                 color='#39ff14', pad=20)
    
    plt.tight_layout()
    plt.savefig('archetype_pie_chart.png', dpi=300, bbox_inches='tight', facecolor='#1a1a1a')
    print("Pie chart saved as 'archetype_pie_chart.png'\n")
    plt.close()
    
    # Print statistics
    print("Archetype Distribution:")
    print("-" * 40)
    for archetype in sorted(archetype_counts.keys()):
        count = archetype_counts[archetype]
        percentage = (count / sum(archetype_counts.values())) * 100
        print(f"{archetype:12} : {count:3} cards ({percentage:5.1f}%)")
    print("-" * 40)
    print(f"{'Total':12} : {sum(archetype_counts.values()):3} cards")

if __name__ == "__main__":
    create_archetype_pie_chart()
