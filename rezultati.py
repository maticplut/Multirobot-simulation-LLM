import matplotlib.pyplot as plt
import pickle
import numpy as np
with open("experiment_data.pkl", "rb") as f:
    data = pickle.load(f)

ctasks = data[0]["ctasks"]
ctimes_random = np.mean([entry["ctimes_random"] for entry in data], axis=0)
ctimes_llm = np.mean([entry["ctimes_llm"] for entry in data], axis=0)
ctimes_cluster = np.mean([entry["ctimes_cluster"] for entry in data], axis=0)

plt.figure(figsize=(5, 3))
plt.plot(ctasks, ctimes_random, label="Naključno")
plt.plot(ctasks, ctimes_llm, label="LLM")
plt.plot(ctasks, ctimes_cluster, label="Hevristika")
plt.xlabel("Število opravljenih nalog", fontsize=14)
plt.ylabel("Čas dokončanja", fontsize=14)
plt.legend( fontsize=12)
plt.xlim(0,9)
plt.tight_layout()
plt.savefig("experiment_results.png")
plt.show()

plt.figure(figsize=(5, 3))
plt.bar(["Naključno", "LLM", "Hevristika"], [ctimes_random[-1], ctimes_llm[-1], ctimes_cluster[-1]], color=['C0', 'C1', 'C2'])
plt.ylabel("Čas dokončanja", fontsize=14)
plt.tight_layout()
plt.savefig("makespan_comparison.png")
plt.show()

print("Končni časi dokončanja:")
print(f"Naključno: {ctimes_random[-1]}")
print(f"LLM: {ctimes_llm[-1]}")
print(f"Hevristika: {ctimes_cluster[-1]}")