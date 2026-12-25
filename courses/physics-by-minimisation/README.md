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
