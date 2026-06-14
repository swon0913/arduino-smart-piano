from music21 import metadata, note, stream


def generate_musicxml(notes, output_path):
    """notes 리스트를 받아 MusicXML 악보 파일을 생성합니다."""
    score = stream.Stream()

    # 악보 제목 설정
    score.metadata = metadata.Metadata()
    score.metadata.title = "Smart Piano Recording"

    for note_name in notes:
        # 예: "C4", "D4" 같은 문자열을 music21의 Note 객체로 변환합니다.
        music_note = note.Note(note_name)

        # 처음 버전에서는 모든 음을 4분음표로 처리합니다.
        music_note.quarterLength = 1.0

        score.append(music_note)

    # musicxml 형식으로 파일을 저장합니다.
    score.write("musicxml", fp=output_path)

    return output_path
