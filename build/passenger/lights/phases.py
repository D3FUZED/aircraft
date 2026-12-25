PH=dict(
 parked=dict(name='Parked, engines off',on=dict(nav=1,logo=1),note='Red beacon off, so ground crew and vehicles may come close.',trigger='From about 20 to 60 seconds after engine shutdown until the pushback clearance.'),
 pushback=dict(name='Pushback and engine start',on=dict(beacon=1,nav=1,logo=1),note='Red beacon on. Vehicles stop and nobody may approach.',trigger='Pushback or start clearance given, doors closed, equipment clear, tug attached. Also used while an aircraft is towed.'),
 taxi=dict(name='Taxiing',on=dict(beacon=1,nav=1,logo=1,taxi=1,turnoff=1),note='Taxi and turnoff lights on while moving.',trigger='Taxi clearance given and the aircraft starts to roll.'),
 hold=dict(name='Holding or giving way',on=dict(beacon=1,nav=1,logo=1),note='Taxi light off tells others that this aircraft is waiting.',trigger='Stopped on a taxiway, or facing another aircraft. Back to taxi just before it moves again.'),
 crossing=dict(name='Crossing a runway',on=dict(beacon=1,nav=1,logo=1,taxi=1,turnoff=1,landing=1,strobe=1),note='Everything on, including the white strobes.',trigger='Crossing clearance given and the nose passes the hold line, until clear of the runway.'),
 lineup=dict(name='Line up and wait',on=dict(beacon=1,nav=1,logo=1,taxi=1,turnoff=1,strobe=1),note='All lights on except the landing lights.',trigger='Line up clearance given and the nose passes the hold line.'),
 takeoff=dict(name='Cleared for take-off',on=dict(beacon=1,nav=1,logo=1,taxi=1,turnoff=1,takeoff=1,landing=1,strobe=1),note='Landing lights come on with the clearance, so others can see it is about to roll.',trigger='Take-off clearance given.'),
 climb=dict(name='After take-off',on=dict(beacon=1,nav=1,logo=1,landing=1,strobe=1),note='Lights on the nose gear go out as the gear comes up.',trigger='Landing gear up. Landing lights stay on to about 10,000 ft.'),
 landing=dict(name='Approach and landing',on=dict(beacon=1,nav=1,logo=1,taxi=1,turnoff=1,takeoff=1,landing=1,strobe=1),note='All forward lights on.',trigger='From about 10,000 ft down. Nose gear lights only once the gear is down. Also used for a go-around until the gear comes up.'),
 arriving=dict(name='Turning onto the stand',on=dict(beacon=1,nav=1,logo=1),note='Taxi light off so the marshaller is not dazzled. The beacon stays on until the engines have run down.',trigger='The turn onto the stand.'),
)
