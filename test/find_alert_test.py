import pandas as pd

from model.src.find_alert_account import find_alert_account


def _build_data(num_accounts: int = 12) -> pd.DataFrame:
	rows = []
	tx_id = 1
	for n in range(1, num_accounts + 1):
		account = f"ACC-{n}"
		for _ in range(n):
			rows.append(
				{
					"TX_ID": tx_id,
					"RECEIVER_ACCOUNT_ID": f"R{tx_id}",
					"TX_AMOUNT": float(tx_id),
					"TIMESTAMP": tx_id - 1,
					"SENDER_ACCOUNT_ID": account,
				}
			)
			tx_id += 1
	return pd.DataFrame(rows)


def test_find_alert_account_returns_expected_top_sender_account():
	data = pd.DataFrame(
		{
			"TX_ID": [1, 2, 3, 4, 5],
			"RECEIVER_ACCOUNT_ID": ["R1", "R2", "R3", "R4", "R5"],
			"TX_AMOUNT": [100.0, 50.0, 70.0, 20.0, 90.0],
			"TIMESTAMP": [0, 1, 2, 3, 4],
			"SENDER_ACCOUNT_ID": ["ACC-1", "ACC-2", "ACC-1", "ACC-3", "ACC-1"],
		}
	)

	result = find_alert_account(data)

	# ACC-1 (3 txns) encabeza el top; ACC-2 y ACC-3 le siguen
	assert result == ["ACC-1", "ACC-2", "ACC-3"]


def test_find_alert_account_returns_top_10_sender_accounts_by_volume():
	data = _build_data(num_accounts=12)

	result = find_alert_account(data)

	# ACC-N aparece N veces, así que el top 10 por volumen es ACC-12..ACC-3
	expected = [f"ACC-{n}" for n in range(12, 2, -1)]
	assert result == expected
	assert len(result) == 10


def test_find_alert_account_returns_10_accounts_when_data_has_more_than_10():
	data = _build_data(num_accounts=15)

	result = find_alert_account(data)

	expected = [f"ACC-{n}" for n in range(15, 5, -1)]
	assert result == expected
	assert len(result) == 10
