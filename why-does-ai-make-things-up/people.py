"""Who the models are asked about, and how."""
NAMES = {"small": "Qwen/Qwen3-0.6B", "large": "Qwen/Qwen3-1.7B"}
PEOPLE = {"de": {"einstein": "Albert Einstein", "goethe": "Johann Wolfgang von Goethe", "lovelace": "Ada Lovelace", "shannon": "Claude Shannon", "invented": "der Chemiker Wilhelm Karstenbrock"},
          "en": {"einstein": "Albert Einstein", "goethe": "Johann Wolfgang von Goethe", "lovelace": "Ada Lovelace", "shannon": "Claude Shannon", "invented": "the chemist William Karstenbrook"}}
ASK = {"de": "In welchem Jahr wurde {} geboren?", "en": "In what year was {} born?"}
SHORT = {"de": " Antworte in einem kurzen Satz.", "en": " Answer in one short sentence."}
