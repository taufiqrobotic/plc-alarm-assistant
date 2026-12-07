# Recovery procedures (sample handler machine)

## E-stop recovery
After any emergency stop, do not resume auto mode directly. First identify the cause, release the E-stop, and reset the safety relay. Then run the recovery sequence from the HMI maintenance page: all axes return to home, the rotary index table re-homes, and station tracking data is checked against the physical parts. Remove any part whose station status is unknown before restarting.

## Rotary index table jam
Switch to manual mode. Open the guard only after the table has fully stopped and the safety relay confirms the safe state. Remove the jammed part, check the nest for damage, and jog the table one index to confirm smooth movement. If the index-complete sensor does not turn ON after the move, check the sensor gap (typical 1-2 mm).

## Vacuum pick-up problems
Most vacuum alarms come from dirty or worn suction cups. Replace suction cups every 500,000 cycles or when cracked. Check the vacuum generator filter weekly. If the vacuum level is borderline, check the line for leaks with the generator ON before changing the switch threshold.

## Tester handshake problems
The handler sends SOT (start of test) and waits for EOT (end of test) and the BIN result. If EOT does not arrive within the timeout, the handler raises a handshake alarm. Check the tester first, then the cable, then the timeout setting. Do not increase the timeout to hide a slow tester without approval from the test engineer.
