#
#    pica2csv.py converts complex PICA data sets, which consist of rows
#    with different key numbers, into a tabular CSV format. Each row is
#    divided into columns according to its key identifiers (e.g. 0100, 0200, 0501, etc.).	
#
#    This project is licensed under the MIT License - see the LICENSE file for details.
#
#	 Copyright (c) 2026 Robert Pfotenhauer
#


import re
import csv
import argparse

def parse_pica_to_csv(input_file, output_file, desired_keys):
	records = []
	current_record = {}
	inside_record = False

	with open(input_file, 'r', encoding='utf-8', errors='replace') as f:
		lines = f.readlines()

	for line in lines:
		line = line.strip()
		if line.startswith('SET:'):
			if inside_record:
				records.append(current_record)
				current_record = {}
			inside_record = True
		elif inside_record:
			match = re.match(r'^([0-9]{4})\s+(.*)$', line)
			if match:
				key, value = match.groups()
				if not desired_keys or key in desired_keys:
					if key in current_record:
						current_record[key] += '; ' + value
					else:
						current_record[key] = value

	if inside_record:
		records.append(current_record)

	if desired_keys:
		columns = sorted(desired_keys)
	else:
		# Use all keys present in records
		all_keys = set()
		for record in records:
			all_keys.update(record.keys())
		columns = sorted(all_keys)

	# Write to CSV
	with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
		writer = csv.DictWriter(csvfile, fieldnames=columns, delimiter=';')
		writer.writeheader()
		for record in records:
			row = {key: record.get(key, '') for key in columns}
			writer.writerow(row)

if __name__ == '__main__':
	parser = argparse.ArgumentParser(description='Convert PICA data to CSV.')
	parser.add_argument('input_file', help='Path to input file')
	parser.add_argument('output_file', help='Path to output CSV file')
	parser.add_argument('--keys', nargs='+', default=None,
						help='List of keys to include (default: all)')
	
	args = parser.parse_args()

	if args.keys:
		desired_keys_set = set(args.keys)
	else:
		desired_keys_set = set()

	parse_pica_to_csv(args.input_file, args.output_file, desired_keys_set)