"""The farm solar page: its words, its rough roof estimator and the form it asks.

This is where the Farm Solar advert lands. Someone has just searched for solar panels
for a farm and clicked, so the page has three jobs, in this order: say the same thing
the advert said, make them want the thing, and get a name and a number.

The advert promises a free solar design and proposal, a fixed cost, a clear payback
and "find out what yours would generate before you spend a penny". Every one of those
phrases is on this page in the same words, because a visitor who does not see what
they clicked on leaves, and Google marks the advert down for it too.

House style, as everywhere on the site: British English, plain words, and no hyphens
or dashes in anything a visitor reads (check_text.py fails the build on one).

On what is claimed here. Econ offers farm solar and wants more of it, but had not yet
fitted a system on a farm when this page was written (Jonathan, 4 December 2026). So
the page speaks as the installer Econ is, with confidence, and never says or hints at
farm jobs that have not happened: no farm case studies, farm photos, farmers' reviews
or counts of farms. The proof is the real 50kW roof at Manningham Concrete in Bradford,
named for what it is (the client is happy to be named). Every figure about that job
comes from its project page in site_content.py, and every other number is either typed
in by the visitor or comes from ESTIMATE below, with its source beside it. When Econ
fits its first farm, put it here beside the Bradford job, or in place of it.
"""

import math

SLUG = 'solar-panels-for-farms'
PATH = '/%s/' % SLUG
THANKS = '/%s/thank-you/' % SLUG
NAME = 'farm-solar'               # the Netlify form name; also the submission label
FORM_ID = 'farm-form'             # where every button on the page scrolls to

HERO = {
    'name': 'Solar for Farms',
    'kicker': 'Farm Solar PV',
    'h1': 'Solar Panels for Farms',
    'lede': 'Put your barn roofs to work. We design solar around your farm and your bills, '
            'with a fixed cost and a clear payback, so you know what your roofs would '
            'generate before you spend a penny.',
    'cta': 'Get My Free Solar Design',
    'caption': 'The roof makes it, the farm uses it, the battery keeps what is left and the grid buys the rest.',
    'title': 'Solar Panels for Farms in Yorkshire | Econ Electrical',
    'description': 'Solar for barns and farm buildings from MCS certified installers in Wakefield. '
                   'A free design and proposal with a fixed cost and a clear payback, for farms '
                   'across Yorkshire.',
}

# ---------------------------------------------------------------- the rough roof estimator
#
# A visitor picks the size of one shed and sees roughly what a roof like it could
# make. It is a guide to get them interested, not a design, and the page says so
# beside the numbers. The arithmetic is deliberately the sort a farmer can check on
# the back of an envelope:
#
#   roof used      = length x width, halved if the panels only go on one side
#   kW of panels   = roof used / m2_per_kw
#   kWh a year     = kW x kwh_per_kw
#   worth a year   = kWh x the share used on the farm x the price they pay a unit
#
# Export income is left out on purpose, so the money figure is the cautious one.
#
# Where the three constants come from:
#
# m2_per_kw = 7. A current panel is about 2 square metres and 450W (the Bradford job
#   was 110 panels for 50kW, so 455W each), which is 4.4 square metres of glass per kW.
#   Permitted development keeps panels a metre in from the roof edge (Class J, see
#   the planning answer below), and farm roofs lose more to rooflights and to rows
#   left clear for access, so about 65% of a slope ends up covered: 4.4 / 0.65 = 6.8.
#   Rounded up to 7, which errs towards a smaller system.
#
# kwh_per_kw = 800. The government's own figures for metered solar in Yorkshire and
#   the Humber give a median of about 808 kWh a year for each kW installed (DESNZ
#   Feed in Tariff load factors, 2024 to 2025, 9.22% over 36,704 systems, as
#   reported at solenta.co.uk/guides/solar-panels-by-region-what-the-same-system-makes).
#   That is real output across every pitch and direction, not a brochure figure. The
#   MCS design figure for a south facing roof in this zone is higher (892 kWh at 35
#   degrees, zone 11), so 800 is cautious for a good roof.
#
# price = 24. Business electricity quotes in November 2026 ran from about 22p to
#   25p a unit before VAT and the Climate Change Levy (switchsquid.com business
#   electricity prices, 1 December 2026). The visitor can move it to what they pay.
#
# Jonathan agreed these three numbers on 4 December 2026.
#
# If any of these change, change them here only: the page and its script both read
# them from this block, and the worked example for visitors without script is
# calculated from them when the site is built.
ESTIMATE = {
    'm2_per_kw': 7,
    'kwh_per_kw': 800,
    'panel_w': 450,
    'price': 24, 'price_min': 15, 'price_max': 40,
    'length': 30, 'length_min': 10, 'length_max': 120,
    'width': 18, 'width_min': 6, 'width_max': 40,
    'sides': [('1', 'One side of the roof'), ('2', 'Both sides of the roof')],
    'sides_default': '1',
    'shares': [('25', 'A quarter'), ('50', 'Half'), ('75', 'Three quarters')],
    'share_default': '50',
}


def near(x):
    """Round half up, the way the page script's Math.round does, so the worked example
    written into the page and the figure the script shows can never differ by one."""
    return int(math.floor(x + 0.5))


def tidy(n, cap):
    """A rough figure, rounded the way a person would say it: to two figures, but never
    coarser than `cap` (the nearest 1,000 kWh, the nearest £100), so anyone checking
    the sum on the back of an envelope lands on the number the page shows."""
    if n <= 0:
        return 0
    step = min(cap, 10 ** max(len(str(int(math.floor(n)))) - 2, 0))
    return near(n / step) * step


def estimate(length, width, sides, share, price_p):
    """The same sum the page script does, so the two can never disagree."""
    e = ESTIMATE
    area = length * width * (0.5 if int(sides) == 1 else 1)
    kw = area / e['m2_per_kw']
    kwh = kw * e['kwh_per_kw']
    return {'kw': near(kw), 'panels': near(kw * 1000 / e['panel_w']),
            'kwh': tidy(kwh, 1000), 'worth': tidy(kwh * int(share) / 100 * price_p / 100, 100)}


WHY = [
    ('warehouse', 'Roofs You Already Own',
     'Barns, sheds and stores have big clear roofs that earn nothing today. The panels go on '
     'the roof, so not an acre comes out of production.'),
    ('sun', 'Power When the Farm Is Working',
     'Milking, cooling, ventilation, grain drying and cold stores all pull power in daylight. '
     'The more of your own power you use, the quicker the system pays for itself.'),
    ('tag', 'A Known Cost, Not a Rising One',
     'What you pay the grid changes every year. What your roof makes does not, and good panels '
     'are built to keep working for 25 years or more.'),
    ('battery-charging', 'Nothing Goes to Waste',
     'Power you cannot use straight away can be stored for the evening or sold to the grid. '
     'We work out which pays better on your farm.'),
]

FARMS = [
    ('thermometer', 'Dairy',
     'Milk cooling, vacuum pumps, hot water and parlour lights run every day of the year. A steady '
     'daily load is what solar pays back best on, and a battery can help with early and late milkings.'),
    ('activity', 'Poultry',
     'Ventilation, lighting and feed systems never stop, and the fans work hardest on the brightest '
     'days, which is exactly when the roof is making the most.'),
    ('gauge', 'Pigs',
     'Ventilation, heat lamps and feed milling make for a high, steady bill. Solar takes a slice '
     'out of every daylight hour of it.'),
    ('sun', 'Arable and Grain',
     'Dryers, fans and conveyors pull hard at harvest, when the days are long. For the rest of the '
     'year the grain store roof can earn from what it exports.'),
    ('warehouse', 'Potato and Vegetable Stores',
     'Refrigeration is one of the biggest loads on any farm, and it climbs with the weather. So does '
     'what the panels make.'),
    ('house', 'Diversified Farms',
     'Farm shops, holiday lets, workshops and liveries all add to the meter. One system can serve '
     'the yard and every business that runs from it.'),
]

# The one real job, described as what it is. The figures are the project page's own.
PROOF = {
    'project': 'commercial-solar-pv-bradford',
    'h2': 'Proven on a Big Working Roof',
    'p': ['This 50kW system is on the roof at Manningham Concrete in Bradford, with its MCS certificate '
          'issued on completion. It is the same job as a farm building: a big roof, heavy use in the '
          'daytime and a system sized from the site’s own bills rather than simply to fill the roof.',
          'In its first ten weeks, 71% of everything it generated was used on site as it was made. '
          'That is the figure that matters, because every unit you use yourself is a unit you do not buy.'],
    'stats': [('50kW', 'system installed'), ('110', 'panels on the roof'),
              ('71%', 'of its power used on site'), ('2', 'weeks to install')],
    'img': 'solarbradford-1',
    'alt': 'The 50kW solar array Econ Electrical installed at Manningham Concrete in Bradford',
    'tag': 'Installed by Econ Electrical, Bradford',
}

OFFER = [
    ('layers', 'A layout for your own roofs',
     'Which buildings to use, where the panels go and how many, drawn on your roofs rather than '
     'lifted from a brochure.'),
    ('sun', 'What your roofs would generate',
     'A yearly figure worked out for your roofs, their pitch and the way they face.'),
    ('gauge', 'How much of it you would use',
     'Taken from your electricity bills, so the system is sized to pay back, not just to fill '
     'the roof.'),
    ('tag', 'A fixed cost',
     'One price for the whole job, in writing, so you know where you stand before you commit.'),
    ('timer', 'A clear payback figure',
     'How long the system takes to pay for itself and what it is worth over 25 years, with the '
     'working shown.'),
    ('battery-charging', 'A straight answer on batteries',
     'We look at it with storage and without. If a battery does not pay its way on your farm, '
     'we will tell you.'),
]

ASSURANCES = [
    ('badge-check', 'MCS certified and NICEIC approved',
     'Check both registers for yourself from the logos on this page.'),
    ('clipboard-check', 'We deal with the network operator',
     'The application to connect is ours to sort out, not yours.'),
    ('shield-check', 'Free, with no obligation',
     'The design is yours to keep, whether you use us or not.'),
]

PROCESS = [
    ('Tell us about the farm',
     'Two minutes on the form below, or ring us. A postcode and a rough idea of your bill is '
     'enough to start.'),
    ('We look at your roofs and bills',
     'We go through your electricity bills, then come out to check the roofs, the structure and '
     'your supply.'),
    ('You get your design and proposal',
     'The layout, what it would generate, the fixed cost and the payback. We go through it with '
     'you and answer every question.'),
    ('We fit it around the farm',
     'Our MCS certified team installs, tests and commissions the system, with the dates planned '
     'around milking, harvest and lambing.'),
]

# The form. Short on purpose: this is a first conversation, not a survey, and every
# extra question costs enquiries. Name, phone, email and postcode are needed to ring
# back and to find the farm; the rest help Jonathan judge the size of the job before
# he picks up the phone and are all optional. Field types are the ones assess_field
# in build.py already knows. 'short' is the label used in the emails.
FIELDS = [
    {'name': 'name', 'label': 'Your name', 'type': 'text', 'required': True,
     'placeholder': 'First and last name', 'autocomplete': 'name'},
    {'name': 'phone', 'label': 'Phone', 'type': 'tel', 'required': True,
     'placeholder': 'Best number to reach you', 'autocomplete': 'tel'},
    {'name': 'email', 'label': 'Email', 'type': 'email', 'required': True,
     'placeholder': 'you@yourfarm.co.uk', 'autocomplete': 'email'},
    {'name': 'postcode', 'label': 'Farm postcode', 'type': 'text', 'required': True,
     'placeholder': 'WF2 7AJ', 'autocomplete': 'postal-code',
     'help': 'So we can find the farm and its roofs before we ring.'},
    {'name': 'business', 'label': 'Farm or business name', 'type': 'text', 'optional': True,
     'placeholder': 'If it has one', 'autocomplete': 'organization'},
    {'name': 'farm_type', 'label': 'Type of farm', 'type': 'select', 'optional': True,
     'options': ['Dairy', 'Beef or sheep', 'Pigs', 'Poultry', 'Arable', 'Potatoes or vegetables',
                 'Mixed', 'Something else']},
    {'name': 'spend', 'label': 'Rough yearly electricity bill', 'short': 'Yearly electricity bill',
     'type': 'select', 'optional': True, 'full': True,
     'options': ['Under £5,000', '£5,000 to £15,000', '£15,000 to £40,000',
                 '£40,000 to £100,000', 'Over £100,000', 'Not sure'],
     'help': 'A rough idea is plenty. It tells us how big a system is worth looking at.'},
    {'name': 'notes', 'label': 'Anything we should know', 'type': 'textarea', 'optional': True,
     'full': True,
     'placeholder': 'Which buildings you have in mind, a new shed going up, the type of roof, '
                    'or anything else worth knowing'},
]
# Filled in by the page script when the visitor has used the estimator, so Jonathan
# can see the shed they had in mind. Never shown back to the customer.
ESTIMATE_FIELD = {'name': 'estimate', 'label': 'Rough estimate they looked at', 'type': 'text'}

# Jonathan read these on 4 December 2026 and confirmed how Econ works: on fibre cement
# and asbestos roofs it surveys first and then says where is best; a structural
# engineer is brought in if a building needs one, which is not usual; export can be
# limited where the grid is tight; the price is one fixed price in writing; and dates
# are planned around milking, harvest and lambing.
FAQS = [
    ('How much do solar panels for a farm cost?',
     'It depends on the size of the system, the roof and how far the cable has to run to your '
     'supply, which is why we do not publish a price list. Your proposal gives one fixed cost for '
     'the whole job, with the payback worked out from your own bills.'),
    ('How long does farm solar take to pay for itself?',
     'It comes down to how much of the power you use on the farm rather than export, and what you '
     'pay for electricity now. Farms with steady daytime loads, such as dairy, poultry and cold '
     'stores, tend to see the shortest paybacks. Your proposal shows the figure for your farm, '
     'with the working.'),
    # Yorkshire figure: see kwh_per_kw above.
    ('Do solar panels really work in Yorkshire?',
     'Yes. Panels work on daylight rather than heat, and they make power on overcast days too. '
     'As a guide, each kW of panels in Yorkshire makes roughly 800 kWh a year.'),
    ('Can panels go on a fibre cement or asbestos roof?',
     'Sometimes, but it needs care. Older fibre cement sheets can contain asbestos and are '
     'fragile, so we survey the roof first and tell you straight whether it can take panels as it '
     'is, needs new sheets first, or whether another building or a ground mounted array is the '
     'better answer.'),
    ('Is my roof strong enough?',
     'Most farm buildings take panels without trouble, and a structural engineer is not usually '
     'needed. We check the structure as part of the survey, and if a building does need one we '
     'bring one in.'),
    # Planning: Town and Country Planning (General Permitted Development) (England)
    # Order 2015, Schedule 2, Part 14, Class J, as amended 21 December 2023 (the 1MW
    # limit was removed). J(c), solar PV above microgeneration size (50kW) on a roof,
    # needs prior approval; listed buildings and scheduled monuments are excluded.
    # Checked on legislation.gov.uk and planningportal.co.uk, 4 December 2026.
    ('Do I need planning permission?',
     'Usually not a full application. Roof mounted panels on farm buildings normally count as '
     'permitted development. Systems above 50kW need a simpler prior approval from the council '
     'first, and listed buildings have their own rules. We check all of this for you as part of '
     'the design.'),
    ('Can my electricity supply take it?',
     'We check your incoming supply and apply to the network operator for you before anything is '
     'installed. Where the local network is tight, the system can be set to limit what it '
     'exports, so you can often still go ahead. A single phase supply limits the size of the system, '
     'so we will also tell you if an upgrade is worth doing.'),
    ('Is a battery worth it on a farm?',
     'Sometimes. If most of your power is used in daylight, a battery adds cost without adding '
     'much. If you milk early and late, or run plant overnight, storing your midday surplus can '
     'make sense. We model it both ways and show you the difference.'),
    # Smart Export Guarantee: gov.uk/feed-in-tariffs/smart-export-guarantee says the
    # installation and installer must be MCS certified or equivalent. MCS covers
    # solar up to 50kW, so larger systems sell their export by agreement instead.
    ('Will I be paid for the power I do not use?',
     'Yes. Smaller systems can join a Smart Export Guarantee tariff, which needs the MCS '
     'certificate we issue on completion. Larger systems usually agree an export rate directly '
     'with a supplier. Your proposal shows what your surplus is likely to be worth.'),
    # Tax: solar panels are plant and machinery (special rate) under HMRC CA22335, and
    # gov.uk/capital-allowances/annual-investment-allowance sets the allowance at £1m.
    # The page points to their accountant and makes no promise about their own position.
    ('Are there grants for farm solar?',
     'Grant schemes for farm equipment and energy open and close through the year, so we check '
     'what is available when we prepare your proposal. We also make sure the numbers stack up '
     'without a grant, so nothing depends on one. Solar counts as plant and machinery for tax, '
     'and your accountant can tell you how the Annual Investment Allowance applies to you.'),
    ('I am a tenant farmer. Can I still have solar?',
     'Often, yes, but you will need your landlord’s consent because the system is fixed to their '
     'building. We can supply the drawings and details they will ask for.'),
    ('How long does it take, and will it disrupt the farm?',
     'As a guide, the 50kW system we fitted in Bradford took two weeks. Most of the work is on '
     'the roof, we agree any short shutdown of the power with you in advance, and we plan the '
     'dates around milking, harvest and lambing.'),
    ('Do you cover my area?',
     'We are based in Wakefield and cover farms and rural businesses across Yorkshire.'),
]

CTA = {
    'kicker': 'Free Farm Solar Design',
    'h': 'Find Out What Your Roofs Could Generate',
    'p': 'A proper design for your own buildings, with a fixed cost and a clear payback figure, '
         'before you spend a penny.',
}


def thanks_steps(first, auto_reply, email):
    return [first,
            ('Within one working day', 'A member of our team rings you to talk through the farm, '
                                       'your bills and the roofs you have in mind.'),
            ('If you have a recent electricity bill',
             ('Reply to our confirmation email with a photo of it. It is the one thing that speeds '
              'your design up.') if auto_reply else
             ('Email a photo of it to %s with your name in the subject. It is the one thing that '
              'speeds your design up.' % email)),
            ('Then', 'We look at your roofs and your bills, come out to the farm, and send your '
                     'design and proposal with a fixed cost and a clear payback figure.')]
