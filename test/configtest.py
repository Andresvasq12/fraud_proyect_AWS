import pytest

from model.config.core import config



@pytest.fixture()
def sample_input_data():
    return config.app_config.dataset_file