import xml.etree.ElementTree as ET

from src.preprocessing.siddham_parser import get_text

NS = "http://www.tei-c.org/ns/1.0"


def test_corrected_reading_is_selected():
    xml = f'<choice xmlns="{NS}"><sic>ph</sic><corr>p</corr></choice>'
    assert get_text(ET.fromstring(xml)) == "p"


def test_original_reading_used_when_no_correction():
    xml = f'<choice xmlns="{NS}"><sic>au</sic></choice>'
    assert get_text(ET.fromstring(xml)) == "au"


def test_unclear_text_is_marked():
    xml = f'<unclear xmlns="{NS}">kṣa</unclear>'
    assert get_text(ET.fromstring(xml)) == "[unclear: kṣa]"


def test_supplied_text_is_marked():
    xml = f'<supplied xmlns="{NS}">samudra</supplied>'
    assert get_text(ET.fromstring(xml)) == "[supplied: samudra]"


def test_gap_attributes_are_preserved():
    xml = f'<gap xmlns="{NS}" reason="illegible" quantity="3" unit="character"/>'
    assert get_text(ET.fromstring(xml)) == "[illegible: 3 character]"


def test_line_break_becomes_space():
    xml = f'<p xmlns="{NS}">vajra<lb/>dhara</p>'
    assert get_text(ET.fromstring(xml)) == "vajra dhara"


def test_nested_text_and_child_tail_are_preserved():
    xml = f'<p xmlns="{NS}">Before <hi>middle</hi> after</p>'
    assert get_text(ET.fromstring(xml)) == "Before middle after"


def test_text_after_choice_is_preserved():
    xml = f'<p xmlns="{NS}">Read <choice><sic>ph</sic><corr>p</corr></choice> here</p>'
    assert get_text(ET.fromstring(xml)) == "Read p here"

def test_adjacent_unclear_elements_preserve_reading():
    xml = f'<p xmlns="{NS}">sph<choice><unclear>u</unclear><unclear>ā</unclear></choice>ra</p>'
    assert get_text(ET.fromstring(xml)) == "sph[unclear: u][unclear: ā]ra"


def test_choice_without_sic_or_corr_preserves_children():
    xml = f'<choice xmlns="{NS}"><unclear>u</unclear><unclear>ā</unclear></choice>'
    assert get_text(ET.fromstring(xml)) == "[unclear: u][unclear: ā]"


def test_gap_tail_and_following_choice_are_preserved():
    xml = f'<p xmlns="{NS}"><gap reason="illegible"/>sph<choice><unclear>u</unclear><unclear>ā</unclear></choice>ra</p>'
    assert get_text(ET.fromstring(xml)) == "[illegible]sph[unclear: u][unclear: ā]ra"
