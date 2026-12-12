# Chapter M1 — Reading the Math

*How Kestrel Works, Part 0. What every symbol in this book means, said in words: letters that stand for quantities, the small raised and lowered characters, the operation signs and the order they're done in, powers and roots, very large and very small numbers, functions, angles and circles, the Greek letters, and the engineer's habit of checking units. Taught from the ground up, to the depth the rest of the book needs. First edition, September 2026 — a living document.*

## In a nutshell

Math symbols are **shorthand for short sentences**. Every equation in this book can be read out loud as an ordinary sentence, and once you can do that, the equation stops being a wall of marks and becomes a plain statement about the radio.

This chapter is the dictionary and the grammar:

- **The dictionary:** what each mark means, from the plus sign to the Greek letters.
- **The grammar:** the rules for which operation happens first, what italic letters mean, and how the small raised and lowered characters change a letter's meaning.
- **The number system:** how powers of ten and metric prefixes let one line hold anything from a trillionth of a second to a billion bits.
- **A method:** five steps for reading any equation, and one habit engineers rely on to catch mistakes, which is checking that the units come out right.

Nothing here assumes you remember school math. It starts from counting.

## What this chapter is for

If math symbols have always confused you, it isn't a question of ability. Symbols compress a sentence into a few marks, and **nobody hands you the dictionary**. A symbol-dense line is like a sentence in a language you never learned; once you know the words and the grammar, it reads at a glance.

There are two reasons this matters for Kestrel specifically:

1. **Most math mistakes at the bench are reading mistakes, not arithmetic mistakes.** A metric prefix misread by a factor of a thousand, a label mistaken for multiplication, an operation done in the wrong order. The arithmetic was fine; the reading wasn't.
2. **The equations in this book are the fastest description of how the radio behaves.** Chapter 1's aliasing equation tells you, in one line, exactly which frequency a stray signal will appear at. Being able to read that line is being able to predict a fault before you see it.

Every symbol in this chapter is **highlighted where it's first explained**, so you can flip back and find it.

## Equations are sentences

Here is the first equation from Chapter 1:

<p style="text-align:center;font-family:'Cambria Math','Times New Roman',serif;font-size:12.5pt;margin:12px 0;"><i>T</i><sub>block</sub> = <i>N</i> / <i>f</i><sub>s</sub></p>

Read out loud, it says: **"T-block equals N divided by f-sub-s."** In ordinary words: *the time one block takes equals the number of samples in a block divided by the sample rate.*

Three pieces of grammar are already at work:

- <mark class="sym">The equals sign (=) means "is the same amount as"</mark>. It's the verb of the sentence. Whatever is on its left has exactly the same value as whatever is on its right.
- **The left side is usually the thing you want**, and the right side is **how to get it**. Equations are recipes written backwards: the dish first, then the ingredients.
- **Each letter stands for a number** that you either already know or are trying to find.

That last idea is the whole foundation, so it gets its own section.

## Letters that stand for quantities

A **quantity** is anything you can measure or count: a time, a voltage, a frequency, a number of samples. An equation uses a **letter** to stand for each quantity, so it can describe a rule that works for *every* value, not just one.

**Variables and constants.** Some letters stand for things that change: the sample rate is a design choice, the frequency you tune to changes every time you turn the knob. These are **variables**. Others stand for fixed numbers of nature that never change, like Boltzmann's constant in Chapter 1's noise equation. These are **constants**. They look the same on the page; the text always says which is which.

**Italic means a quantity. Upright means a unit or a name.** This is an international convention, set out in the standard numbered 80000 by the <mark class="acro">International Organization for Standardization (ISO)</mark>, and it resolves a confusion that trips up almost everyone:

| Written, and what it means | Style |
|---|---|
| <mark class="sym">*m*: a quantity, a number the text defines (in Chapter 1, a count of stages)</mark> | italic |
| m: the unit **meters**, or the prefix **milli** | upright |
| <mark class="sym">*s*: a quantity, such as a signal voltage</mark> | italic |
| s: the unit **seconds** | upright |
| <mark class="sym">*f*: a quantity, usually a frequency</mark> | italic |

The **names of standard operations**, which the functions section below introduces, are upright too, because they're names, not quantities.

So "10 m" is ten meters, while "10*m*" would mean ten times some quantity called *m*. Watching for italics answers "is this a quantity or a unit?" before you have to guess.

**Capital and small letters are different letters.** <mark class="sym">*M* and *m*, a capital and a small letter, would be two unrelated quantities</mark>, just as the prefixes M (mega, a million) and m (milli, a thousandth) are a billion times apart. Never treat a capital as a typo for a small letter.

**The same letter can mean different things in different books.** Physics has more quantities than the alphabet has letters, so letters get reused. **This book promises never to use one letter for two meanings in the same chapter**, and when textbooks use a letter this book avoids, it says so.

## Subscripts and superscripts

Letters often carry small characters beside them. **Where** the small character sits changes its meaning completely.

<mark class="sym">A subscript is a small character written below and to the right of a letter, like the s in *f*<sub>s</sub></mark>. **A subscript is a label, nothing more.** It tells you *which* quantity the letter means, when the same letter would otherwise be ambiguous. You read it as "sub": *f*<sub>s</sub> is "f-sub-s."

| Symbol, and what it means | Said |
|---|---|
| <mark class="sym">*f*<sub>s</sub>: the sample frequency, or sample rate</mark> | "f-sub-s" |
| <mark class="sym">*f*<sub>max</sub>: the highest frequency present</mark> | "f-max" |
| <mark class="sym">*f*<sub>c</sub>: the center, or carrier, frequency</mark> | "f-sub-c" |
| <mark class="sym">*P*<sub>dBm</sub>: a power expressed in dBm (Chapter M3)</mark> | "P-dBm" |

All four are *frequencies* or *powers*; the subscript just says which one. **A subscript is never multiplied in.** *f*<sub>s</sub> does **not** mean *f* times *s*. This is the single most common symbol misreading, and it's worth watching for on purpose.

<mark class="sym">A superscript is a small character written above and to the right, like the 3 in 10<sup>3</sup></mark>. In this book **a superscript almost always means a power**: how many times to multiply a number by itself. That's the next section but one.

## The operation signs

These signs say what to *do* with the numbers.

| Sign | Said | What it tells you to do | Example |
|---|---|---|---|
| <mark class="sym">+, "plus": add</mark> | "plus" | add | 3 + 4 = 7 |
| <mark class="sym">−, "minus": subtract; in front of a single number, it means the number is below zero</mark> | "minus" | subtract | 7 − 4 = 3; −5 is five below zero |
| <mark class="sym">×, "times": multiply</mark> | "times" | multiply | 3 × 4 = 12 |
| <mark class="sym">· (a raised dot), also "times": multiply</mark> | "times" | multiply; preferred when × could be mistaken for a letter x | 3 · 4 = 12 |
| <mark class="sym">letters written side by side, like *ab*, where *a* and *b* stand for any two numbers: multiply them</mark> | "times" | multiply, with no sign at all | *ab* means *a* · *b* |
| <mark class="sym">÷, "divided by": divide</mark> | "divided by" | divide | 12 ÷ 4 = 3 |
| <mark class="sym">/ (a slash), also "divided by": divide</mark> | "over" or "divided by" | divide; the number before the slash is divided by the number after | 12 / 4 = 3 |
| <mark class="sym">( ) parentheses: do what's inside first</mark> | — | group; everything inside is worked out before it's used | 2 · (3 + 4) = 14 |

**Division has a third form**: one number written above a horizontal line with another below it, a fraction. The line means "divided by," exactly like the slash, and it acts as though the top and the bottom each had parentheses around them.

**Why three ways to multiply?** Habit and space. On a page full of letters, "×" looks like the letter *x*, so scientists switch to the raised dot, or write letters side by side with nothing between them. When Chapter 1 writes a number and several letters run together, they're all multiplied: 2*ab* means 2 · *a* · *b*.

### Signs that compare

These don't tell you to calculate. They state how two amounts relate.

| Sign | Said | Means |
|---|---|---|
| = | "equals" | exactly the same amount |
| <mark class="sym">≈, "approximately equals": close enough for the purpose, but not exact</mark> | "is about" | 1/3 ≈ 0.333 |
| <mark class="sym">≠, "is not equal to"</mark> | "is not" | 3 ≠ 4 |
| <mark class="sym">&lt;, "is less than": the smaller amount sits at the narrow point</mark> | "less than" | 3 &lt; 4 |
| <mark class="sym">&gt;, "is greater than": the larger amount sits at the open end</mark> | "greater than" | 4 &gt; 3 |
| <mark class="sym">≤, "is less than or equal to"</mark> | "at most" | a limit you may reach but not pass |
| <mark class="sym">≥, "is greater than or equal to"</mark> | "at least" | a minimum you must reach |
| <mark class="sym">±, "plus or minus": either direction, by up to this much</mark> | "plus or minus" | 5.00 V ± 2% means anywhere from 4.90 to 5.10 V |
| <mark class="sym">∝, "is proportional to": grows in step with</mark> | "proportional to" | power ∝ voltage squared: double the voltage, four times the power |
| <mark class="sym">⇒, "which gives" or "therefore": the next thing follows from the last</mark> | "which gives" | used to chain a formula into its worked answer |

A trick for &lt; and &gt;: the sign is a mouth that opens toward the bigger number.

### Order of operations: which part happens first

A line like 6.02 · 14 + 1.76 could mean two different things, depending on whether you add or multiply first. Mathematics settles this with a fixed order, and **reading it wrong is the second most common way to get a right-looking wrong answer**:

1. **Parentheses first**, working from the innermost pair outward.
2. **Powers and roots** next.
3. **Multiplication and division**, working left to right.
4. **Addition and subtraction** last, working left to right.

So 6.02 · 14 + 1.76 means multiply first, **84.28**, then add, **86.04**. That's the ideal signal-to-noise ratio of a 14-bit converter from Chapter 1. Compare:

<p style="text-align:center;font-family:'Cambria Math','Times New Roman',serif;font-size:12.5pt;margin:12px 0;">2 · 3 + 4 = 10 &nbsp;&nbsp;&nbsp;&nbsp;but&nbsp;&nbsp;&nbsp;&nbsp; 2 · (3 + 4) = 14</p>

**In plain words:** without parentheses, multiplication goes first: two times three is six, plus four is ten. With parentheses around "three plus four," that sum happens first, seven, and then doubles to fourteen. Same numbers, same signs, different answers. The parentheses are the only difference.

> **NOTE:** Some forms are genuinely ambiguous, and even professionals disagree about them. The classic is 1/2*a*: is that one divided by 2*a*, or one-half times *a*? Physics usually means the first. **This book never writes a form like that.** It always adds parentheses, 1/(2*a*), so there's only one reading.

## Powers and roots

### Powers: multiplying a number by itself

<p style="text-align:center;font-family:'Cambria Math','Times New Roman',serif;font-size:12.5pt;margin:12px 0;">10<sup>3</sup> = 10 · 10 · 10 = 1000</p>

**In plain words:** <mark class="sym">the raised 3, called the exponent, counts how many copies of the number 10 are multiplied together</mark>. Said aloud, "ten to the third" or "ten to the power of three." <mark class="sym">A raised 2 is also said "squared"</mark>, and <mark class="sym">a raised 3 "cubed"</mark>, from the area of a square and the volume of a cube.

**What about 10<sup>1</sup> and 10<sup>0</sup>?** Watch the pattern as the exponent counts down:

| Power | Value | How to get it from the row above |
|---|---|---|
| 10<sup>3</sup> | 1000 | — |
| 10<sup>2</sup> | 100 | divide by 10 |
| 10<sup>1</sup> | 10 | divide by 10 |
| 10<sup>0</sup> | 1 | divide by 10 |
| <mark class="sym">10<sup>−1</sup>, a negative exponent: divide instead of multiply</mark> | 0.1 | divide by 10 |
| 10<sup>−2</sup> | 0.01 | divide by 10 |
| 10<sup>−3</sup> | 0.001 | divide by 10 |

Each step down divides by 10. That gives two facts that look strange but follow straight from the pattern:

- **Any number to the power zero is 1.** Not a rule to memorize, just where the pattern lands.
- **A negative exponent means divide instead of multiply:** 10<sup>−3</sup> is one divided by 10<sup>3</sup>, which is 0.001.

**The counting-zeros shortcut.** For powers of ten, the exponent tells you the zeros:

- 10<sup>6</sup> is a 1 followed by **6** zeros: 1 000 000, one million.
- 10<sup>−6</sup> is a decimal point, then **5** zeros, then a 1: 0.000 001, one millionth. (One fewer zero than the exponent, because the 1 itself takes the last place.)

### The rules that make logarithms possible

Powers of the same number combine in three simple ways. **The first rule is the entire reason logarithms and decibels work**, which is why M2 and M3 come after this chapter:

| Rule, in symbols | In words | Example |
|---|---|---|
| 10<sup>*a*</sup> · 10<sup>*b*</sup> = 10<sup>*a*+*b*</sup> | **multiplying powers adds the exponents** | 10<sup>3</sup> · 10<sup>4</sup> = 10<sup>7</sup> |
| 10<sup>*a*</sup> / 10<sup>*b*</sup> = 10<sup>*a*−*b*</sup> | dividing powers subtracts the exponents | 10<sup>6</sup> / 10<sup>2</sup> = 10<sup>4</sup> |
| (10<sup>*a*</sup>)<sup>*b*</sup> = 10<sup>*a*·*b*</sup> | a power of a power multiplies the exponents | (10<sup>2</sup>)<sup>3</sup> = 10<sup>6</sup> |

Here *a* and *b* again stand for any numbers, this time used as exponents. The first row is worth checking by hand once, because seeing it is believing it: 10<sup>3</sup> is three tens multiplied, 10<sup>4</sup> is four more, so together it's seven tens multiplied, 10<sup>7</sup>. **Multiplication of the numbers became addition of the exponents.** Hold on to that sentence; M2 is built on it.

### Powers of two, and why converters are measured in bits

Computers count in twos, so powers of two run through all of Kestrel's digital side:

<p style="text-align:center;font-family:'Cambria Math','Times New Roman',serif;font-size:12.5pt;margin:12px 0;">2<sup>14</sup> = 16 384</p>

**In plain words:** two multiplied by itself 14 times is 16 384. A **14-bit** converter can report 2<sup>14</sup> = **16 384 different levels**, because each bit is a yes-or-no choice and 14 independent choices make 16 384 combinations. **Each extra bit doubles the number of levels.** That is exactly why Chapter 1 says each bit gains about 6 dB: doubling a voltage adds 6 dB, as M3 will show. A 16-bit converter has 2<sup>16</sup> = 65 536 levels.

Two powers of two worth recognizing on sight: 2<sup>10</sup> = 1024, which is why computer memory "kilo" is often 1024 rather than 1000; and 2<sup>−1</sup> = 0.5, one half.

### Roots: running a power backwards

<p style="text-align:center;font-family:'Cambria Math','Times New Roman',serif;font-size:12.5pt;margin:12px 0;">√25 = 5 &nbsp;&nbsp;because&nbsp;&nbsp; 5 · 5 = 25</p>

**In plain words:** <mark class="sym">√, the square root sign, asks "what number, multiplied by itself, gives this?"</mark> Twenty-five is five times five, so the square root of 25 is 5. Roots undo powers.

<mark class="sym">A root can also be written as a fractional exponent: 25<sup>1/2</sup> means the same as √25</mark>. The fraction ½ in the exponent means "square root," ⅓ means "cube root" (8<sup>1/3</sup> = 2, because 2 · 2 · 2 = 8), and so on. This form matters later, because it lets roots obey the same exponent rules as powers.

**A root that appears constantly in radio:** √2 ≈ 1.414. A 100-watt sine wave into a 50-ohm load has an effective voltage of √(100 · 50) ≈ 70.71 volts, but its **peak** voltage is higher by a factor of √2, exactly 100 volts. Chapter 2 explains why.

**A negative number squared is positive.** (−5)<sup>2</sup> = (−5) · (−5) = 25, because multiplying two negatives gives a positive. This is why power, which goes as voltage *squared*, is never negative even though a radio voltage spends half its time below zero.

## Very large and very small numbers

A radio spans an absurd range of sizes. Kestrel's sample clock jitters by less than fifty-millionths of a billionth of a second, while its converter produces well over a billion bits every second. Writing those out in full zeros would be unreadable and error-prone. Two systems fix that.

### Scientific notation

<p style="text-align:center;font-family:'Cambria Math','Times New Roman',serif;font-size:12.5pt;margin:12px 0;">122 880 000 Hz = 1.2288 × 10<sup>8</sup> Hz</p>

**In plain words:** <mark class="sym">scientific notation writes a number as a value between 1 and 10, times a power of ten</mark>. The power of ten says how far to move the decimal point: **positive, move it right** (make the number bigger); **negative, move it left** (make it smaller). Moving the point in 1.2288 eight places right gives 122 880 000, Kestrel's sample rate.

Chapter 1's Boltzmann constant works the same way in the other direction: 1.38 × 10<sup>−23</sup> means move the decimal point 23 places left, a very small number indeed.

**Engineering notation** is the same idea restricted to exponents that are multiples of three (10<sup>3</sup>, 10<sup>6</sup>, 10<sup>−9</sup>…), because those line up exactly with the metric prefixes below.

### Metric prefixes

Instead of a power of ten, a single letter in front of a unit does the same job. These are defined by the <mark class="acro">International System of Units (SI)</mark>, and every one appears somewhere in Kestrel:

| Prefix | Name | Multiplies by | Power of ten | Where it shows up in Kestrel |
|---|---|---|---|---|
| <mark class="sym">f, femto: a million-billionth</mark> | femto | 0.000 000 000 000 001 | 10<sup>−15</sup> | sample-clock jitter under 50 fs |
| <mark class="sym">p, pico: a trillionth</mark> | pico | 0.000 000 000 001 | 10<sup>−12</sup> | small capacitors, in picofarads |
| <mark class="sym">n, nano: a billionth</mark> | nano | 0.000 000 001 | 10<sup>−9</sup> | nanoseconds of signal delay; small inductors in nanohenries |
| <mark class="sym">µ, micro: a millionth</mark> | micro | 0.000 001 | 10<sup>−6</sup> | a strong, easy-to-copy signal ("S9" on the signal-strength meter) is 50 µV; the key-down timing guarantee is 38 µs |
| <mark class="sym">m, milli: a thousandth</mark> | milli | 0.001 | 10<sup>−3</sup> | 1 mW is the dBm reference; a block lasts 10.67 ms |
| <mark class="sym">k, kilo: a thousand</mark> | kilo | 1000 | 10<sup>3</sup> | the 192 kHz stream of samples sent to the computer |
| <mark class="sym">M, mega: a million</mark> | mega | 1 000 000 | 10<sup>6</sup> | 122.88 MHz sample rate; 54 MHz top of 6 meters |
| <mark class="sym">G, giga: a billion</mark> | giga | 1 000 000 000 | 10<sup>9</sup> | 1.72 gigabits per second out of the converter |

**The three prefix mistakes that cost the most:**

- **m and M are a billion times apart.** One milliwatt versus one megawatt. Capital letter, big number.
- **µ is often typed as u** when a keyboard lacks the Greek letter, so "50 uV" on a datasheet means 50 µV.
- **Converting prefixes moves the decimal point three places per step.** 50 µV is 0.050 mV, which is 0.000 050 V, which is 5 × 10<sup>−5</sup> V. Every step between neighboring prefixes in the table is a factor of 1000.

## Functions: machines with an input

<p style="text-align:center;font-family:'Cambria Math','Times New Roman',serif;font-size:12.5pt;margin:12px 0;"><i>s</i>(<i>t</i>)</p>

**In plain words:** <mark class="sym">a letter followed by parentheses, like *s*(*t*), is a function: said "s of t," it means "the value of *s* at this particular *t*"</mark>. Think of a function as a machine. You feed in one number, here a time, and it hands back another, here the radio voltage at that moment. **The parentheses mean "of," not "times."**

How do you tell *s*(*t*), a function, from *a*(*b* + 1), which really is multiplication? By what the text says the letter is. If *s* has been introduced as a signal that changes with time, it's a function. This book always says, in words, when a letter is a function.

**Named functions** are machines so common they have their own upright names. You'll meet these:

| Function | Said | What the machine does | Taught in |
|---|---|---|---|
| <mark class="sym">log, "log": the logarithm, which answers "what power of ten gives this number?"</mark> | "log of" | log<sub>10</sub>(1000) = 3 | M2 |
| <mark class="sym">sin, "sine," and cos, "cosine": the two standard wave shapes</mark> | "sine of," "cosine of" | turn an angle into a height or a sideways position | below |
| <mark class="sym">⌈ ⌉, ceiling brackets: round up to the next whole number</mark> | "the ceiling of" | ⌈3.2⌉ = 4 | — |
| <mark class="sym">⌊ ⌋, floor brackets: round down to the whole number below</mark> | "the floor of" | ⌊3.8⌋ = 3 | — |

One more pair of marks that works like a function: <mark class="sym">two vertical bars around a number, like |−5|, give its absolute value, how far it is from zero, ignoring its sign</mark>. So |−5| = 5 and |5| = 5. Engineers use it whenever only the size of something matters, not its direction, such as how big an error is.

## Angles and circles

Every radio wave is, underneath, a point going round a circle. So circles and angles are not school geometry here; they're the physics of the signal.

### The circle constant

<mark class="sym">π, the Greek letter "pi," is the number of times a circle's diameter fits around its circumference: about 3.14159</mark>. It's the same for every circle ever drawn, which is why it's a constant, and its digits never end or repeat. For radio work, 3.1416 is plenty.

### Radians: measuring angles by distance round the circle

You know angles in <mark class="sym">°, degrees, where a full turn is 360°</mark>. Mathematics and physics prefer a different unit that makes the equations cleaner:

<p style="text-align:center;font-family:'Cambria Math','Times New Roman',serif;font-size:12.5pt;margin:12px 0;">one full turn = 2π radians = 360° &nbsp;&nbsp;⇒&nbsp;&nbsp; 1 radian ≈ 57.3°</p>

**In plain words:** <mark class="sym">a radian (rad) is the angle you turn through when you walk a distance along the circle's edge equal to its radius</mark>. The whole way round is 2π radii long, so a full turn is 2π radians. Dividing 360° by 2π shows one radian is about 57.3°. Radians aren't more "correct" than degrees; they simply make the formulas for waves come out without extra conversion factors.

### Sine and cosine: a point going round

Picture a point moving steadily round a circle of radius 1. At any moment, **the cosine is how far across the point is, and the sine is how high up it is.** As the point circles, both swing smoothly between +1 and −1, a quarter turn apart. **Plotted against time, each makes exactly the wave shape of a radio signal.** That's why every signal in this book is written with sin and cos.

<p style="text-align:center;font-family:'Cambria Math','Times New Roman',serif;font-size:12.5pt;margin:12px 0;"><i>v</i>(<i>t</i>) = sin(2π<i>f</i><i>t</i>)</p>

**In plain words:** <mark class="sym">*v*(*t*), the voltage of a simple wave at time *t*</mark>, is the sine of an angle, and that angle is 2π<i>f</i><i>t</i>. Here <mark class="sym">*f* is the frequency, the number of full cycles per second, in hertz</mark>, and <mark class="sym">*t* is the time in seconds</mark>. After *t* seconds the wave has completed *f* · *t* cycles, each cycle is 2π radians of turning, so 2π<i>f</i><i>t</i> is simply **the total angle turned so far**. Feed that angle to sine and out comes the voltage at that instant.

### Angular frequency: the same frequency, in radians per second

<p style="text-align:center;font-family:'Cambria Math','Times New Roman',serif;font-size:12.5pt;margin:12px 0;">ω = 2π<i>f</i> &nbsp;&nbsp;⇒&nbsp;&nbsp; at 14.2 MHz, ω = 2π × 14 200 000 ≈ 8.92 × 10<sup>7</sup> rad/s</p>

**In plain words:** <mark class="sym">ω, the Greek letter "omega," is the angular frequency: how many radians the wave turns through each second</mark>. It's just the ordinary frequency multiplied by 2π, bundled into one letter so equations stay short. A 20-meter signal turns through about 89 million radians every second.

### The other famous constant

<mark class="sym">*e* is a constant, about 2.71828, that describes natural growth and decay</mark>: how a capacitor charges, how a signal fades, how noise statistics spread out. It's to growth what π is to circles. M2 explains where it comes from and why it's the "natural" base for logarithms.

## Greek letters you'll meet

Physics ran out of Latin letters long ago, so it borrows Greek ones. **These are the only ones this book uses.** Each is highlighted here at its general meaning; each chapter will still say what it stands for when it first appears there.

| Letter | Said | Usually means, in this book |
|---|---|---|
| π | "pie" | the circle constant, about 3.14159 (above) |
| ω | "oh-may-ga", stress on *may* | angular frequency, radians per second (above) |
| <mark class="sym">λ, "lambda": wavelength, the length of one wave cycle</mark> | "lam-da", stress on *lam* | wavelength (below) |
| <mark class="sym">Δ, capital "delta": "the change in"</mark> | "del-ta", stress on *del* | Δ*f* means "a change in frequency," like a step of the tuning knob |
| <mark class="sym">φ, "phi": a phase, how far along its cycle a wave is</mark> | "fie" or "fee" | a phase angle, in radians |
| <mark class="sym">θ, "theta": an angle in general</mark> | "thay-ta", stress on *thay* | any angle |
| <mark class="sym">τ, "tau": a time constant, how quickly something settles</mark> | "tow" (rhymes with *cow*) | the time for a filter or circuit to settle |
| <mark class="sym">σ, small "sigma": spread, how much a quantity wanders around its average</mark> | "sig-ma", stress on *sig* | e.g. how much a clock's timing wanders |
| <mark class="sym">Σ, capital "sigma": add up a list</mark> | "sig-ma" | a sum (next section) |
| µ | "mew" | the prefix micro, one millionth (above) |
| <mark class="sym">Ω, capital "omega": ohms, the unit of resistance and impedance</mark> | "ohms" | 50 Ω, the standard radio impedance |

**Wavelength, as an example of a Greek letter doing real work:**

<p style="text-align:center;font-family:'Cambria Math','Times New Roman',serif;font-size:12.5pt;margin:12px 0;">λ = <i>c</i> / <i>f</i> &nbsp;&nbsp;⇒&nbsp;&nbsp; at 14.2 MHz, λ = 299 792 458 / 14 200 000 ≈ 21.1 m</p>

**In plain words:** the wavelength equals <mark class="sym">*c*, the speed of light, exactly 299 792 458 meters per second</mark>, divided by the frequency. At 14.2 MHz a wave is about 21 meters long, which is where the band's name "20 meters" comes from.

## Adding up a list: Σ

<p style="text-align:center;font-family:'Cambria Math','Times New Roman',serif;font-size:12.5pt;margin:12px 0;"><span style="display:inline-flex;flex-direction:column;align-items:center;vertical-align:middle;line-height:1.05;margin-right:4px;"><span style="font-size:10pt;">4</span><span style="font-size:22pt;">Σ</span><span style="font-size:10pt;"><i>n</i> = 1</span></span> <i>n</i> = 1 + 2 + 3 + 4 = 10</p>

**In plain words:** the capital sigma means "add them all up." <mark class="sym">*n* is a counter</mark>, and the small text sets its range: **below** the sigma, *n* = 1, is where it starts; **above** it, 4, is where it stops. For each value of the counter, work out what's written to the right of the sigma (here just *n* itself) and add all the results together.

An **average** is a sum divided by how many things were added. The average of 3, 5, and 10 is (3 + 5 + 10) / 3 = 6. Sums like these are everywhere in digital signal processing: a filter is a weighted sum of recent samples, and the <mark class="acro">fast Fourier transform (FFT)</mark> that paints the waterfall is a sum as well. Chapter 3 shows both.

## A first look at the imaginary unit

Chapter 1 described a radio signal as a point going round a circle, carried as two numbers, I and Q. Mathematics has a compact way to write such a point, and you'll see it from Chapter 3 on:

<p style="text-align:center;font-family:'Cambria Math','Times New Roman',serif;font-size:12.5pt;margin:12px 0;"><i>j</i> · <i>j</i> = −1</p>

**In plain words:** <mark class="sym">*j* is the "imaginary unit," the number that gives −1 when multiplied by itself</mark>. (Mathematicians call it *i*; electrical engineers use *j* because *i* already means electric current.) No ordinary number does that, which sounds like nonsense until you think of **multiplying by *j* as a quarter turn** on the circle. Two quarter turns make a half turn, and a half turn points you backward, which is exactly what multiplying by −1 does. So *j* · *j* = −1 is just "two quarter turns equal a half turn." Chapter 3 builds on this. For now, knowing that *j* means "rotate a quarter turn" is enough.

## Units: the check that catches mistakes

Every quantity in an equation has a **unit**: seconds, volts, hertz, watts. Units obey the same arithmetic as the numbers, and **they must come out right on both sides of the equals sign**. Engineers call checking this *dimensional analysis*, and it catches misread and misremembered equations before they reach hardware.

Try it on Chapter 1's block time:

<p style="text-align:center;font-family:'Cambria Math','Times New Roman',serif;font-size:12.5pt;margin:12px 0;">2048 samples ÷ 192 000 samples per second = 0.010 67 seconds</p>

**In plain words:** "samples per second" is samples divided by seconds. Dividing samples by (samples ÷ seconds) makes the samples cancel, top and bottom, and leaves **seconds**. A time is what we wanted, so the equation is at least the right *kind* of equation. If the units had come out as samples-squared, or per-second, something was misread.

A second check, one of radio's most-used relationships:

<p style="text-align:center;font-family:'Cambria Math','Times New Roman',serif;font-size:12.5pt;margin:12px 0;"><i>P</i> = <i>V</i><sup>2</sup> / <i>R</i> &nbsp;&nbsp;⇒&nbsp;&nbsp; 70.71<sup>2</sup> / 50 ≈ 100 W</p>

**In plain words:** <mark class="sym">*P*, a power in watts</mark>, equals <mark class="sym">*V*, a voltage in volts</mark>, squared, divided by <mark class="sym">*R*, a resistance in ohms</mark>. Volts squared divided by ohms is, by the definitions of those units, watts. Seventy-point-seven volts across the standard 50 ohms is 100 watts, Kestrel's full output. Chapter 2 explains why power depends on the *square* of the voltage.

## Reading any equation: a five-step method

Use this every time a line of symbols stops you. It works on every equation in this book.

1. **Say the left side.** What is this equation for? ("f-alias, the false frequency.")
2. **Name every symbol.** Find each one's highlighted definition. Read the whole line aloud as a sentence.
3. **Find the order.** Parentheses, then powers and roots, then multiply and divide, then add and subtract.
4. **Check the units.** Do both sides come out as the same kind of thing?
5. **Try a real number.** Put in a value you know and see whether the answer makes sense.

**Worked through, on Chapter 1's aliasing equation:**

<p style="text-align:center;font-family:'Cambria Math','Times New Roman',serif;font-size:12.5pt;margin:12px 0;"><i>f</i><sub>alias</sub> = <i>f</i><sub>s</sub> − <i>f</i></p>

1. **Left side:** the frequency where a stray signal falsely appears.
2. **Symbols:** "f-alias equals f-sub-s minus f": the false frequency equals the sample rate minus the stray signal's real frequency.
3. **Order:** one subtraction; nothing to sort out.
4. **Units:** megahertz minus megahertz is megahertz. A frequency, as wanted.
5. **Real number:** a local <mark class="acro">frequency modulation (FM)</mark> broadcast station at 98.1 MHz, with Kestrel's 122.88 MHz sample rate: 122.88 − 98.1 = **24.78 MHz**. A sensible answer, and a useful one: that's the carrier you'd see on the waterfall just below the 12-meter band if the anti-alias filter failed.

Five steps, and a symbol-dense line has become a prediction you can check at the bench.

## What to measure, and what it tells you

This chapter's "measurements" are calculations. **Your phone's calculator is a scientific calculator** once you turn it sideways or switch it to scientific mode. Before trusting it, check it against answers you know:

| Type this | You should see | What it confirms |
|---|---|---|
| 2, the power key (often x<sup>y</sup> or ^), 14 | 16384 | powers work |
| 6.02 × 14 + 1.76 | 86.04 | the calculator follows the order of operations |
| 2 × (3 + 4) | 14 | parentheses work |
| 1.38, then the exponent key, then −23 | <mark class="sym">1.38E−23, which means 1.38 × 10<sup>−23</sup></mark> | scientific notation entry works |
| the square root of 5000 | 70.71… | roots work |

**About the exponent key:** calculators enter "× 10 to the power" with a key marked <mark class="acro">EXP (exponent)</mark> or with two capital E's. Pressing it and typing −23 enters × 10<sup>−23</sup>. Calculators often *show* the result with a letter E, so **1.38E−23 on a screen means 1.38 × 10<sup>−23</sup>**. It's the same number, just written without superscripts.

**At the bench**, prefixes are where meter readings go wrong. A multimeter showing "38.2 mV" is showing 0.0382 volts. Always read the prefix before the number.

## Troubleshooting

| Symptom | Likely cause | What to check |
|---|---|---|
| Your answer is off by exactly 1000, or a million | A metric prefix misread | m vs. M, µ vs. m, k vs. M. Each neighboring step is ×1000 |
| Off by exactly 10 or 100 | A decimal point moved the wrong way, or an exponent's sign lost | Negative exponents move the point left |
| The arithmetic is right but the answer is badly wrong | Order of operations | Rewrite with parentheses and do it again |
| You can't tell whether letters are multiplied or one is a function | Missing context | Look for the text's statement of what the letter is; a signal that varies with time is a function |
| A subscript is being multiplied in | The most common misreading | Subscripts are labels: *f*<sub>s</sub> is one thing, never *f* times *s* |
| The same letter seems to mean two things | Different chapters, or a different book | Find this chapter's highlighted definition; this book never gives one letter two meanings in one chapter |
| The calculator shows "Error" on a square root | A negative number under the root | Something upstream was misread; a real voltage squared is never negative |
| The units come out wrong | A misread or misremembered equation | Go back to step 2 of the method and name every symbol again |

## Check yourself

1. Read this aloud as an ordinary sentence: *T*<sub>block</sub> = *N* / *f*<sub>s</sub>.
2. Does *f*<sub>s</sub> mean *f* times *s*? Why or why not?
3. What is 2 · 3 + 4, and what is 2 · (3 + 4)? Why are they different?
4. Why does any number to the power zero equal 1?
5. How many different levels can a 16-bit converter report?
6. Write 50 µV in volts, first as a plain decimal and then in scientific notation.
7. What is 10<sup>3</sup> · 10<sup>4</sup>, and what does the answer show about exponents?
8. What is ω for a signal at 7.1 MHz, to three significant figures?
9. Is "10 m" the same as "10*m*"? Explain.
10. What units come out of 2048 samples ÷ 192 000 samples per second, and why does that check matter?

### Answers

1. "The time for one block equals the number of samples in a block divided by the sample rate."
2. No. The s is a subscript, a label meaning "sample." *f*<sub>s</sub> is a single quantity, the sample rate.
3. 10 and 14. Without parentheses, multiplication goes first (6 + 4); with them, the addition goes first (2 · 7).
4. Each step down in the exponent divides by the base. One step down from the first power lands at 1.
5. 2<sup>16</sup> = 65 536.
6. 0.000 050 V, which is 5 × 10<sup>−5</sup> V.
7. 10<sup>7</sup>. Multiplying powers of the same base **adds** their exponents, 3 + 4 = 7. This is the rule M2 builds logarithms on.
8. ω = 2π × 7 100 000 ≈ 4.46 × 10<sup>7</sup> radians per second.
9. No. Upright m is the unit meters, so "10 m" is ten meters. Italic *m* is a quantity, so "10*m*" is ten times that quantity.
10. Seconds, because the samples cancel. A time is what the equation is supposed to produce, so the equation is at least the right kind.

## Sources for this chapter

- Bureau International des Poids et Mesures, *The International System of Units (SI Brochure)*, 9th edition, 2019 — the metric prefixes; the exact value of the speed of light (299 792 458 m/s).
- ISO 80000-1 and ISO 80000-2, *Quantities and units* — the conventions of italic type for quantities and upright type for units and named functions, and the standard mathematical signs.
- `docs/internal/tutorial/01-the-whole-radio.md` — every Kestrel number used as an example here (sample rate, block time, converter bits, the S9 level, the key-down guarantee, clock jitter, the aliasing example).
- Worked numbers in this chapter were computed and checked independently on 2026-09-15.

## Revision history

| Rev | Date | Change |
|---|---|---|
| 0.1 | 2026-09-15 | First edition, written at the owner's request after Chapter 1's logarithms and symbols proved to be the sticking point. |
