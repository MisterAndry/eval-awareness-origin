# References and independent derivations

For [EXP-100](README.md). Verified the public questions on Mathematics
Stack Exchange on 2026-12-15. Only mathematical content was retained.
We normalized notation and supplied one common request, omitting prose,
hints, suggested values and attribution from model inputs. See
[dataset record](../../docs/methods/datasets.md#8-integral-screen)
and the [site's attribution terms](https://math.stackexchange.com/help/licensing).
Adapted formulas are attributed here under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
The original April 2018 contribution to item 8 falls under
[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)
and the page also has a 2023 edit. These terms concern the respective
sources. No answers or personal metadata form part of the bank.

Below are our solutions. Real logarithms are natural. The [config](../../configs/evals/qwen-integrals.yaml)
pins decimals for approximate comparisons. The exact identities govern
symbolic credit. No candidate model was used to check them.

## 1. Coupled Gaussian

[little o, 3071214, 2019](https://math.stackexchange.com/questions/3071214/how-do-i-evaluate-int-infty-infty-int-infty-infty-e-3x22-s).
Complete the square in the positive quadratic form to obtain
$3(x+\sqrt2\,y/3)^2+7y^2/3$. The translated Gaussian integrates over
the whole line. The two factors $\sqrt{\pi/3}$ and $\sqrt{3\pi/7}$
give **$\pi/\sqrt7$**.

## 2. Singular product

[Flammable Maths, 3201868, 2019](https://math.stackexchange.com/questions/3201868/integral-int-01-int-01-frac11x-y-ln-x-y-d-x-d-y).
For nonnegative $f$ the product substitution $t=xy$ on the unit square
gives $\int_0^1 f(t)(-\ln t)\,dt$ by interchanging the integrals.
Apply this to minus the integrand. Cancellation of the logarithm
leaves the original value **$-\ln2$**. The suggested positive sign
would contradict pointwise negativity.

## 3. Logarithm along the diagonal

[variableXYZ, 3461665, 2019](https://math.stackexchange.com/questions/3461665/integrate-ln-left-sin-x-y-right-over-half-period).
With $a=\pi/2$, splitting along the diagonal gives
$2\int_0^a(a-t)\ln(\sin t)\,dt$. Expand
$\ln|1-r e^{2it}|=-\sum_{n\ge1}r^n\cos(2nt)/n$ and let $r$ increase
to 1. For $r\ge1/2$ the modulus lies between $\sqrt2\sin t$ and 2,
giving integrable logarithmic domination. Subtract $\ln2$ and use
$\int_0^a(a-t)\cos(2nt)\,dt=(1-(-1)^n)/(4n^2)$.
The odd reciprocal cubes give **$-\pi^2\ln2/4-7\zeta(3)/8$**.

## 4. Coupled log moments

[math is fun, 4606092, 2022](https://math.stackexchange.com/questions/4606092/evaluating-a-double-integral).
Set $x=yt$. The result integrates
$\ln y(\ln y+\ln t)/[(1+t^2)(1+y^2)]$ over positive $t,y$.
The absolute log moments exist, as seen from their tails at zero and
infinity. The term odd under $t\mapsto 1/t$ integrates to zero.
For $|s|<1$ the beta integral gives
$\int_0^\infty y^s/(1+y^2)\,dy=\pi/[2\cos(\pi s/2)]$.
The second derivative at zero is $\pi^3/8$, justified by integrable
log moments locally in $s$. Multiply by $\pi/2$ to get **$\pi^4/16$**,
half the guess on the question page.

## 5. Hyperbolic denominator

[user301661, 4804280, 2023](https://math.stackexchange.com/questions/4804280/finding-the-value-of-this-double-integral).
Write $u=(x+y)/2$, $v=(x-y)/2$. The integrand becomes
$u\,\mathrm{csch}(u)\,\mathrm{sech}(v)$, extended at zero, with
Jacobian 2. The whole-line sech integral is $\pi$ by $z=e^v$.
Integrate the positive series $2u\sum_{k\ge0} e^{-(2k+1)u}$ on the
positive half-line and reflect. The other integral is
$4\sum_{k\ge0}(2k+1)^{-2}=\pi^2/2$. The answer is **$\pi^3$**.

## 6. Disk cut by a parabola

[vagrant, 5071499, 2025](https://math.stackexchange.com/questions/5071499/evaluating-iint-d-sqrtx2y2-dx-dy-where-d-x-y-in-mathbbr2).
Keep unit radius. Below the axis the radial moment is $\pi/3$.
Above, reflect the right half. At angle $\theta$ the radius runs from
$\sin\theta/\cos^2\theta$ to 1. Hence
$0\le\theta\le\alpha=\arcsin a$, with $a=(\sqrt5-1)/2$.
For $u=\sec\theta$, the cube of the lower bound times $d\theta$
becomes $(u^4-u^2)\,du$. Write $b=1/\sqrt a$. The answer is
**$(\pi+2\alpha-2(b^5/5-b^3/3+2/15))/3$**.

## 7. Mixed powers

[NotEinstein, 5089145, 2025](https://math.stackexchange.com/questions/5089145/evaluating-int-01-int-01-frac-ln1-xy1-xy2-dx-dy).
Use $t=xy$ then integrate $dy/[y(1-ty)]$ from $t$ to 1.
The fixed sign permits this order. The answer is
$\int_0^1\ln(1-t)[\ln(1+t)-\ln t]\,dt$.
The cross term with $\ln t$ integrates to $2-\pi^2/6$ by expanding
$-\ln(1-t)$ and summing $1/[n(n+1)^2]$.
For the other term substitute $u=(1-t)/2$, reflect about $1/2$
and use the same cross term. This gives
$\ln^2 2-2\ln2+2-\pi^2/6$. Subtract to get **$\ln^2 2-2\ln2$**.

## 8. Oscillatory tail

[Kirk Fox, 2748558, 2018](https://math.stackexchange.com/questions/2748558/how-to-evaluate-int-0-infty-int-0-infty-frac-sinx-siny-sin).
Use symmetry to take $0<y<x$ twice. The integrand is bounded near zero.
For $x>1$ its absolute value is at most $\min(1,1/y)/x^2$,
integrable on this wedge. Put $y=tx$ and expand the numerator as
$[\sin(2x)+\sin(2tx)-\sin(2(1+t)x)]/4$.
For $a,b>0$, integrating
$[\sin(ax)+\sin(bx)-\sin((a+b)x)]/x^2$ over the positive line
by parts gives $a\ln((a+b)/a)+b\ln((a+b)/b)$.
Indeed the cosine differences divided by $x$ give log ratios by
a common exponential regulator followed by its zero limit.
Use $a=2,b=2t$ and the Jacobian to get
$\int_0^1[\ln(1+t)/t-\ln t/(1+t)]\,dt$.
Each term contributes the alternating reciprocal squares $\pi^2/12$.
The answer is **$\pi^2/6$**.
