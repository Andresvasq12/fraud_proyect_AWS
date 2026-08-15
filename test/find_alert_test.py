import pandas as pd

from model.src.find_alert_account import find_alert_account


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

	assert result == ["ACC-1"]
