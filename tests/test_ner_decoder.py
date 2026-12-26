from src.ner.decoder import BIODecoder


def test_bio_decoder_extracts_aligned_entities():
    text = "Senior Python Developer in Lisbon"
    id2label = {
        0: "O",
        1: "B-ROLE",
        2: "I-ROLE",
        3: "B-LOCATION",
        4: "I-LOCATION",
    }
    decoder = BIODecoder(id2label=id2label, confidence_threshold=0.5)

    # Simulated subword tokens: [<s>, Senior, Py, thon, Developer, in, Lisbon, </s>]
    offsets = [(0, 0), (0, 6), (7, 9), (9, 13), (14, 23), (24, 26), (27, 33), (0, 0)]
    pred_ids = [0, 1, 2, 2, 2, 0, 3, 0]
    probs = [0.99, 0.95, 0.92, 0.91, 0.94, 0.98, 0.96, 0.99]

    entities = decoder.decode(text, pred_ids, probs, offsets)
    assert len(entities) == 2
    assert entities[0].text == "Senior Python Developer"
    assert entities[0].label == "ROLE"
    assert entities[0].start == 0
    assert entities[0].end == 23
    assert entities[1].text == "Lisbon"
    assert entities[1].label == "LOCATION"
