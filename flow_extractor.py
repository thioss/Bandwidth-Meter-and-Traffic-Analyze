import subprocess
import re
import csv
import time

def collect_flow_stats(switch_name, interval_seconds, max_duration, output_filename):
    with open(output_filename, mode='w', newline='') as csv_file:
        csv_writer = csv.writer(csv_file)
        csv_writer.writerow(['Timestamp', 'Switch', 'Packets', 'Bytes', 'Match_Rules', 'Actions'])
        
        start_time = time.time()
        
        while time.time() - start_time < max_duration:
            timestamp = time.strftime('%H:%M:%S')
            
            result = subprocess.run(['sudo', 'ovs-ofctl', 'dump-flows', switch_name], 
                                    capture_output=True, text=True)
            
            for line in result.stdout.splitlines():
                if "n_packets" in line and "n_bytes" in line and "priority" in line:
                    packets = re.search(r'n_packets=([0-9]+)', line)
                    bytes_count = re.search(r'n_bytes=([0-9]+)', line)
                    actions = re.search(r'actions=(.*)', line)
                    
                    # Extract match conditions to identify specific UDP traffic streams
                    match_rules = line.split('priority=')[1].split('actions=')[0] if 'priority=' in line else 'N/A'
                    
                    if packets and bytes_count:
                        csv_writer.writerow([
                            timestamp,
                            switch_name,
                            packets.group(1),
                            bytes_count.group(1),
                            match_rules.strip().strip(','),
                            actions.group(1) if actions else 'N/A'
                        ])
            
            time.sleep(interval_seconds)

if __name__ == '__main__':
    try:
        collect_flow_stats('s1', 2, 60, 'sdn_flow_stats.csv')
    except KeyboardInterrupt:
        pass
        
