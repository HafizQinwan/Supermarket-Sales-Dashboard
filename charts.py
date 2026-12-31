import matplotlib.pyplot as plt
import seaborn as sns

def setup_chart(title, xlabel="", ylabel=""):
    plt.title(title)
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.tight_layout()