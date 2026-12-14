def parse_value(s):
    try:
        f = float(s)
        if '.' not in s and 'e' not in s.lower():
            return int(s)
        return f
    except ValueError:
        return s

def parse_csv(line):
    return [parse_value(x.strip()) for x in line.split(',')]

def parse_csv_file(content):
    lines = content.strip().split('\n')
    return [parse_csv(line) for line in lines if line.strip()]