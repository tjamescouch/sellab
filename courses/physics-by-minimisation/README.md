# Physics by Minimisation

A laboratory course built on [sel](https://github.com/tjamescouch/sel) and [sellab](https://github.com/tjamescouch/sellab). Much of physics can be stated as "the configuration that makes this integral smallest": a soap film's area, a quantum state's energy, a bent rod's elastic energy. A selection states that directly, with a function as the unknown. To compute it the function has to be written with finitely many numbers, a basis, and the answer is the best one that basis can express.

**The one claim it teaches:** a PDE answer is only as good as its basis, and you can check that.

**Audience:** advanced undergraduates or first-year graduate students in physics, engineering or applied mathematics.

**Prerequisite:** [Selections and Solvers](../selections-and-solvers/README.md).

## Labs

| Lab | Title | Length | Focus |
|---|---|---:|---|
| [Lab 00](lab00-schrodinger/README.md) | Every basis gives a certified answer | 90 min | A quantum ground state from 6 to 48 terms: energies that approach from above, an energy that converges twice as fast as its wavefunction, and checking without the exact answer (`schrodinger.sel`) |
| [Lab 01](lab01-catenoid/README.md) | An area below the least possible | 90 min | A soap film between two rings pulled past the point where it exists: a certified film that is not the smallest surface, an impossible area from a coarse integration rule, and a bound that needs no solver (`catenoid.sel`) |
| [Lab 02](lab02-elastica/README.md) | A basis too small is a rod too stiff | 90 min | A buckling rod in five bases: two terms hold straight to load 12 where Euler's is 9.87, certified and without warning; and the lowest state the model allows is a rod turned end for end (`elastica.sel`) |
| [Lab 03](lab03-hydrogen/README.md) | The box is part of the basis | 90 min | Hydrogen's two lowest states with the wall moved from 4 to 240 Bohr radii: a bound state with positive energy, a ground state that worsens as the box grows, and a different good box for each state (`hydrogen.sel`) |
| [Lab 04](lab04-soapfilm/README.md) | The area converged; the film did not | 90 min | A soap film on a wavy wire at three heights, checked against the zero-mean-curvature equation the program never states: area, height and curvature converge at three rates, and on the tall wire the slope at the wire does not converge at all (`soapfilm.sel`) |
| [Lab 05](lab05-bec/README.md) | A lower energy from a smaller box | 90 min | A trapped condensate in four boxes with nothing pinned at the wall: the smallest box gives the lowest energy, certified; the density at the wall and a virial identity catch it (`bec.sel`, rotation off) |

## How the labs fit together

| Lab | What stood in for the function | What went wrong | The check that caught it |
|---|---|---|---|
| 00 | too few polynomial terms | energy more than double, certified | grow the basis; energies come down from above |
| 01 | a family that cannot hold the true shape, and a coarse integration rule | an area below the least possible | a bound known from outside; sel's own refusal |
| 02 | a basis that cannot bend the right way | a threshold at 12 where it is 9.87, certified | grow the basis and watch the threshold |
| 03 | a wall that pins the function | a bound state with positive energy; a ground state that worsens in a huge box | move the wall, and the terms with it |
| 04 | polynomials, for a film that is steep at its edge | area right to five figures, slope at the wire unsettled | the equation the minimiser satisfies |
| 05 | a box with nothing pinned at its edge | the lowest energy from the worst box | the density at the wall; a virial identity |

Labs 00, 02 and 04 are about the functions the basis can write. Labs 03 and 05 are about where they live. Lab 01 is about how they are integrated. In every lab but 01, the wrong answers were certified: the certificate is a statement about the search inside the basis.

## After this course

Students should ask of any computed field: what was the function written in, where did it live, and how was it integrated; which quantity do I need, and has that quantity stopped changing; what must the true answer satisfy that I did not impose; and is there a bound no answer may cross.
