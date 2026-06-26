import matplotlib.pyplot as plt


def create_gold_chart(data, output_path="charts/gold_chart.png"):
    plt.figure(figsize=(12, 6))

    plt.plot(data.index, data["Close"], label="Cena złota")
    plt.plot(data.index, data["SMA_50"], label="SMA 50")
    plt.plot(data.index, data["SMA_200"], label="SMA 200")

    plt.title("Cena złota — GC=F")
    plt.xlabel("Data")
    plt.ylabel("Cena USD")
    plt.legend()
    plt.grid(True)

    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()

    return output_path