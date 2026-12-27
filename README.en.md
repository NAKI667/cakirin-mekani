# Çakır’ın Mekanı

[Türkçe](README.md)

Blackjack, European roulette and coin toss share a starting balance of 1,000 fictional points. There are no payments, withdrawals or real-money wagers.

![Roulette with fictional points](screenshot.png)

## Play immediately

Download [cakir_casino/Cakir.html](cakir_casino/Cakir.html) and open it in a browser. The standalone edition runs JavaScript offline without Python or an account. Refreshing the page resets the balance and game history.

## Local accounts and saved history

From the project directory, run this command with Python 3.11 or later.

```sh
python -m cakir_casino.web
```

On Windows you can substitute `py -3` for `python`. No additional packages are required. If the browser does not open, visit the 127.0.0.1 address printed in the terminal. Choose **English**, enter an alias and a password unique to this game, then select **Register**. Choose **Sign in** on subsequent visits. Stop the server with Ctrl+C.

When launched from the same directory, the browser and terminal share a SQLite database and use separate sessions. Completed rounds are saved in `.cakir_casino/`. Set `CAKIR_CASINO_HOME` to change this location. An unfinished blackjack hand expires with the session. This application is intended for local use on one device.

## Games

- **Blackjack** · Deal, then hit or stand. The dealer stands on 17. A natural blackjack pays 3:2.
- **Roulette** · Red or black pays 1:1. Zero pays 35:1.
- **Coin toss** · Select heads or tails and flip. A correct guess pays 1:1. This screen shows the five most recent results across all games, including the change and closing balance.

Each browser round costs 10 points. Use the top bar to control sound, theme and language. Animations respect the device’s reduced motion setting.

## Terminal and tests

```sh
python -m pip install -e ".[dev]"
python -m cakir_casino --help
python -m pytest
```

If terminal characters render incorrectly on Windows, run `python -X utf8 -m pytest`. Tests use synthetic accounts in temporary directories.

To optionally create the first administrator, run `python -m cakir_casino setup-admin` and follow the prompts. The command refuses to create a second administrator. New installations have no preset accounts. Existing databases are unchanged. Select a fresh data directory to avoid carrying over legacy default accounts.

## License

Code and documentation are available under the [MIT License](LICENSE). Third-party components retain their own licenses.
