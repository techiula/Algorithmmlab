def read_file(filename):
    try:
        file = open(filename, 'r')
        content = file.read()
        return content
    except FileNotFoundError:
        print(f"Error: File '{filename}' not found")
    except PermissionError:
        print(f"Error: You don't have permission to read the file: '{filename}'")
    except Exception as e:
        print(f"An unexpected error occurred: '{e}'")

def read_first_line(filename):
    file = open(filename, 'r')
    line1 = file.readline().strip()
    return line

if __name__ == '__main__':
    content = read_file('file.txt')
    print(content)
