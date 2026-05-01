# Most Active Cookie

Command-line program that prints the most active cookie or cookies for a UTC date.

## Requirements

- Python 3.11+
- Standard library only

## Usage

```sh
./most_active_cookie cookie_log.csv -d 2018-12-09
```

If multiple cookies are tied for the highest count, each cookie is printed on its own line.

## Tests

```sh
python3 -m unittest discover -s tests
```
