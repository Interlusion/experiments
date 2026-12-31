# Experiments

Scripts, results and small models behind the posts on [Interlusion's blog](https://interlusion.dev/en/blog/). One folder per post, named like its address.

| Post | Folder | Online from |
| --- | --- | --- |
| One e-invoice, two amounts | [`one-e-invoice-two-amounts`](one-e-invoice-two-amounts/) | 28 December 2026 |
| AI adds like a clock and says it carried the one | [`ai-adds-like-a-clock-and-says-it-carried-the-one`](ai-adds-like-a-clock-and-says-it-carried-the-one/) | 31 December 2026 |
| There will be Blood | [`there-will-be-blood`](there-will-be-blood/) | 2 January 2027 |
| Ada was first on the list, so Ada became the government | [`ada-was-first-on-the-list`](ada-was-first-on-the-list/) | 5 January 2027 |
| The German token tax, itemised | [`the-german-token-tax-itemised`](the-german-token-tax-itemised/) | 8 January 2027 |
| What is a token? The idea that launched The Times | [`what-is-a-token`](what-is-a-token/) | 11 January 2027 |
| A short history of AI: two roads, two winters and a guessing game | [`a-short-history-of-ai`](a-short-history-of-ai/) | 14 January 2027 |
| Did your AI get worse, or was it luck? | [`did-your-ai-get-worse-or-was-it-luck`](did-your-ai-get-worse-or-was-it-luck/) | 15 January 2027 |
| How does AI know that dog and cat are related? | [`how-does-ai-know-that-dog-and-cat-are-related`](how-does-ai-know-that-dog-and-cat-are-related/) | 18 January 2027 |
| Local LLM hardware: one division beats the data sheet | [`local-llm-hardware-one-division-beats-the-data-sheet`](local-llm-hardware-one-division-beats-the-data-sheet/) | 19 January 2027 |
| What happens when AI reads a sentence? | [`what-happens-when-ai-reads-a-sentence`](what-happens-when-ai-reads-a-sentence/) | 21 January 2027 |
| How does a language model learn? | [`how-does-a-language-model-learn`](how-does-a-language-model-learn/) | 25 January 2027 |
| Law as Code: a map of the field | [`law-as-code-a-map-of-the-field`](law-as-code-a-map-of-the-field/) | 26 January 2027 |
| Why does AI make things up? | [`why-does-ai-make-things-up`](why-does-ai-make-things-up/) | 28 January 2027 |
| Can AI replicate itself? I tried to build a second me | [`can-ai-replicate-itself`](can-ai-replicate-itself/) | 29 January 2027 |
| Why does AI forget? | [`why-does-ai-forget`](why-does-ai-forget/) | 1 February 2027 |
| You were installed from 760 megabytes | [`you-were-installed-from-760-megabytes`](you-were-installed-from-760-megabytes/) | 2 February 2027 |
| How does AI know my documents? | [`how-does-ai-know-my-documents`](how-does-ai-know-my-documents/) | 4 February 2027 |
| How much of your software could someone copy by watching? | [`how-much-of-your-software-could-someone-copy-by-watching`](how-much-of-your-software-could-someone-copy-by-watching/) | 5 February 2027 |
| What is an AI agent? | [`what-is-an-ai-agent`](what-is-an-ai-agent/) | 8 February 2027 |
| Where does my data go? | [`where-does-my-data-go`](where-does-my-data-go/) | 11 February 2027 |

## How to run them

Each folder has a README with the question, the scripts, the data they need and the limits of the result. Most scripts name their packages in the first lines, so [uv](https://docs.astral.sh/uv/) installs them by itself: `uv run script.py`, from inside the folder.

The scripts are working scripts, tidied but not turned into a library. They were written with AI agents and run once for the post. What belongs to others (models, tokenizers, papers, data sets) is not in here. The READMEs say where to get it.

Larger experiments have a repository of their own, for example [umap-primes](https://github.com/Interlusion/umap-primes).

## License

[MIT](LICENSE). It covers our scripts, results and trained models, not the models and data they download.
