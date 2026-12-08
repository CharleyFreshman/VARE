def parse_line(line):
    return line.split(",")


def parse_rows(lines):
    return [parse_line(line) for line in lines]
