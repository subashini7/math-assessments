"""Check how the lines of a question break when it is printed.

    python3 tests/test_layout.py

test_templates.py checks that no template ever prints a line that ends inside a word.
This checks the code it relies on, with text that used to print badly.
"""
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parent.parent))   # the library is in the repository root
import templates as T

N = T.NBSP
PICTURE = {"kind": "any"}           # only whether there is one matters here


def lines(text, figure=None):
    q = {"text": text, "figure": figure}
    q["text"] = T.lay_out(q)
    assert not T.chopped(q), (text, T.chopped(q))
    assert T.text_height(q) <= T.MAX_HEIGHT, text
    return [" ".join(l.replace(N, " ").split()) for l in T.printed_lines(q)]


def test_a_chopped_word_is_noticed():
    assert T.chopped({"text": T.nb("What time is it? It is 4:50 in the afternoon, or a little after that"), "figure": None})
    assert not T.chopped({"text": "What time is it? It is 4:50 in the afternoon, or a little after that", "figure": None})


def test_a_list_of_letters_breaks_between_choices():
    got = lines("Which make 10? Write all the letters. " + T.nb("A: 8 and 3  B: 5 and 5  C: 7 and 3  D: 5 and 4"))
    for choice in ("A: 8 and 3", "B: 5 and 5", "C: 7 and 3", "D: 5 and 4"):
        assert any(choice in l for l in got), got


def test_a_choice_wider_than_the_column_breaks_at_a_space():
    got = lines("Which is true? " + "    ".join(T.nb(f"{a}: For every {n} red beads there are {m} small blue beads")
                                                 for a, n, m in (("A", 7, 5), ("B", 5, 7))))
    assert " ".join(got).count("beads") == 4, got


def test_choices_start_on_their_own_line():
    assert lines(f"About how much is 42{N}+{N}42? A:{N}80{N}{N}{N} B:{N}50{N}{N}{N} C:{N}130") \
        == ["About how much is 42 + 42?", "A: 80 B: 50 C: 130"]


def test_choices_that_fit_beside_the_question_stay_there():
    assert lines(f"Which is odd? A:{N}4{N}{N}{N} B:{N}5") == ["Which is odd? A: 4 B: 5"]


def test_points_and_sums_stay_whole():
    got = lines("What is the slope of the line through (0, –5) and (2, –11)?")
    assert any("(0, –5)" in l for l in got), got
    got = lines("Write the missing number. 5 × 882 = 4,000 + __ + 10")
    assert "5 × 882 = 4,000 + __ + 10" in got, got


def test_mixed_numbers_and_units_stay_whole():
    for pad in range(1, 30):        # wherever the end of the line falls
        got = lines("x" * pad + " planter is 2 1/2 m deep and 1 3/4 cm thick, with 8 mL in it")
        for part in ("2 1/2 m", "1 3/4 cm", "8 mL"):
            assert any(part in l for l in got), (part, got)


def test_a_letter_stays_with_its_choice():
    for pad in range(1, 30):
        got = lines("x" * pad + " Which? A: How old is Maya? B: How tall is the door? C: How many days are in May?")
        assert not any(l.endswith(("A:", "B:", "C:")) for l in got), got


def test_a_long_equation_breaks_outside_its_brackets():
    up = "<super>2</super>"
    got = lines(f"Write the missing number. (7x{up} – 5x + 7) – (8x{up} + 4x – 5) = –x{up} + __x + 12")
    for part in ("(7x2 – 5x + 7)", "(8x2 + 4x – 5)", "= –x2 + __x + 12"):
        assert any(part in l for l in got), got


def test_a_sum_too_long_for_a_line_still_breaks():
    lines("Write as one number: " + T.nb(" + ".join(["100,000"] * 8)))


def test_layout_does_not_change_the_words():
    for text in (f"Which is it? A:{N}one{N}{N}{N} B:{N}two{N}{N}{N} C:{N}" + T.nb("three and quite a lot more than that"),
                 "From (1, 2) to (3, 4), then 5 + 6 = 11. Write x<super>2</super> + 3x &le; 7"):
        assert T.wording(T.lay_out({"text": text, "figure": None})) == T.wording(text)


def test_turned_shapes_stay_in_their_box():
    import math, pictures
    for shape, pts in pictures.FLAT.items():
        for turn in range(0, 360, 5):
            k, t = pictures._turned(shape, turn), math.radians(turn)
            for a, b in pts if turn else []:
                assert max(abs(a * math.cos(t) - b * math.sin(t)), abs(a * math.sin(t) + b * math.cos(t))) * k <= .5001, (shape, turn)


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name[5:].replace("_", " "))
