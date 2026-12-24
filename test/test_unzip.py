from extract.unzip_raw import classify, county_of


def test_classify_nal():
    assert classify("NAL16F202601.csv") == "nal"


def test_classify_sdf():
    assert classify("SDF16F202601.csv") == "sdf"


def test_classify_unknown():
    assert classify("readme.txt") is None
    assert classify("NAP16F202601.csv") is None  # tangible property file, not used


def test_classify_lowercase():
    assert classify("nal16f202601.csv") == "nal"
    assert classify("sdf16f202601.csv") == "sdf"


def test_county_of():
    assert county_of("NAL16F202601.csv") == "16"  # Broward
    assert county_of("SDF23F202601.csv") == "23"  # Miami-Dade
    assert county_of("NAL60F202601.csv") == "60"  # Palm Beach
