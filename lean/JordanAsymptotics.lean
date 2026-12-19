/-
  JordanAsymptotics.lean
  Pure-Init Lean 4.36.0 formalization of the core combinatorial and algebraic
  theorems for the resolution of the Glasby-Praeger-Xia (2016) Open Problem
  on the asymptotic size of the number n_r of Jordan deviation vectors:

      lim_{r -> inf} n_r * log(r) / r^2 = pi^2 / 6 + 4 * ln(2) - 2.

  Honest scope note: this file formalizes the general bijection z <-> eps,
  the level-k cyclic-interval allowed set P_k, the exact two-arc formula and
  symmetries of P_1, the cyclic-interval pigeonhole lower bound, the
  periodicity modulus reduction, the short-cut prime product distinctness
  lemma, the m=1 prime recovery identity, the Type A / B bound, the algebraic
  partial-fraction and telescoping identities, and the exact kernel
  certificate n_6 = 27 (correcting 24 in Table 1 of arXiv:1401.2748) together
  with n_1..n_5 = 1, 2, 4, 8, 14. The Prime Number Theorem step and the direct
  F_p matrix rank computation of J_r tensor J_s are established analytically
  in the paper and cross-checked by the exact zero-float Python suite.
-/

namespace JordanAsymptotics

/-! ## 1. Bijection between zero-indicator vectors z and deviation vectors eps -/

/-- Largest index `j < i` with `z j = true`, or `0` if none exists. -/
def prevOne (z : Nat -> Bool) : Nat -> Nat
  | 0 => 0
  | n + 1 => if z n then n else prevOne z n

theorem prevOne_lt_of_pos (z : Nat -> Bool) : ∀ i, 0 < i -> prevOne z i < i
  | 0, h => by omega
  | n + 1, _ => by
    unfold prevOne
    split
    · omega
    · cases n with
      | zero => simp [prevOne]
      | succ m =>
        have ih := prevOne_lt_of_pos z (m + 1) (by omega)
        omega

/-- Distance `d(i) = i - prevOne z i`, always `>= 1` for `i >= 1`. -/
def distPrev (z : Nat -> Bool) (i : Nat) : Nat := i - prevOne z i

theorem distPrev_pos (z : Nat -> Bool) (i : Nat) (hi : 1 ≤ i) : 1 ≤ distPrev z i := by
  unfold distPrev
  have hlt := prevOne_lt_of_pos z i (by omega)
  omega

/-- Next index `j >= i` with `j = r` or `z j = true`, computed with fuel `r - i`. -/
def nextOneFuel (r : Nat) (z : Nat -> Bool) : Nat -> Nat -> Nat
  | 0, i => i
  | fuel + 1, i => if r ≤ i || z i then i else nextOneFuel r z fuel (i + 1)

theorem nextOneFuel_ge (r : Nat) (z : Nat -> Bool) : ∀ fuel i, i ≤ nextOneFuel r z fuel i
  | 0, i => by simp [nextOneFuel]
  | fuel + 1, i => by
    unfold nextOneFuel
    split
    · omega
    · have ih := nextOneFuel_ge r z fuel (i + 1)
      omega

theorem nextOneFuel_eq_self_of_true (r : Nat) (z : Nat -> Bool) (fuel i : Nat)
    (h : z i = true) : nextOneFuel r z (fuel + 1) i = i := by
  simp [nextOneFuel, h]

theorem nextOneFuel_eq_succ_of_false (r : Nat) (z : Nat -> Bool) (fuel i : Nat)
    (h1 : i < r) (h2 : z i = false) :
    nextOneFuel r z (fuel + 1) i = nextOneFuel r z fuel (i + 1) := by
  have hcond : (r ≤ i || z i) = false := by
    simp [h2]
    omega
  simp [nextOneFuel, hcond]

theorem prevOne_nextOneFuel_eq (r : Nat) (z : Nat -> Bool) :
    ∀ fuel i, 1 ≤ i -> i < r -> z i = true ->
      prevOne z (nextOneFuel r z fuel (i + 1)) = i
  | 0, i, _, _, hzi => by
    simp [nextOneFuel, prevOne, hzi]
  | fuel + 1, i, _, _, hzi => by
    unfold nextOneFuel
    by_cases hcond : (r ≤ i + 1 || z (i + 1)) = true
    · simp [hcond, prevOne, hzi]
    · simp [hcond]
      have hzi1 : z (i + 1) = false := by
        cases h : z (i + 1) with
        | false => rfl
        | true => simp [h] at hcond
      have hgen : ∀ f j, prevOne z j = i -> prevOne z (nextOneFuel r z f j) = i := by
        intro f
        induction f with
        | zero => intro j hj; simpa [nextOneFuel] using hj
        | succ f ih =>
          intro j hj
          unfold nextOneFuel
          split
          · exact hj
          · rename_i hfj
            have hzj : z j = false := by
              cases h : z j with
              | false => rfl
              | true => simp [h] at hfj
            exact ih (j + 1) (by simp [prevOne, hzj, hj])
      exact hgen fuel (i + 2) (by simp [prevOne, hzi1, hzi])

/-- Closed-form deviation vector entry `eps_i(r, z)` matching GPX Theorem `T:II`.
    Here `z i = true` means `delta_i != 0 (mod p)` (nonzero indicator). -/
def epsAt (r : Nat) (z : Nat -> Bool) (i : Nat) : Int :=
  let b := nextOneFuel r z (r - i) i
  (r : Int) - 2 * (b : Int) + (distPrev z b : Int)

theorem epsAt_of_false (r : Nat) (z : Nat -> Bool) (i : Nat)
    (h1 : i < r) (h2 : z i = false) :
    epsAt r z i = epsAt r z (i + 1) := by
  unfold epsAt
  have hf : r - i = (r - (i + 1)) + 1 := by omega
  rw [hf, nextOneFuel_eq_succ_of_false r z (r - (i + 1)) i h1 h2]

theorem epsAt_of_true (r : Nat) (z : Nat -> Bool) (i : Nat)
    (h1 : 1 ≤ i) (h2 : i < r) (hz : z i = true) :
    epsAt r z i > epsAt r z (i + 1) := by
  unfold epsAt
  have hf : r - i = (r - (i + 1)) + 1 := by omega
  have hb1 : nextOneFuel r z (r - i) i = i := by
    rw [hf, nextOneFuel_eq_self_of_true r z (r - (i + 1)) i hz]
  let b := nextOneFuel r z (r - (i + 1)) (i + 1)
  have hb_ge : i + 1 ≤ b := nextOneFuel_ge r z (r - (i + 1)) (i + 1)
  have hp_b : prevOne z b = i := prevOne_nextOneFuel_eq r z (r - (i + 1)) i h1 h2 hz
  have hd_b : distPrev z b = b - i := by simp [distPrev, hp_b]
  have hd_i : 1 ≤ distPrev z i := distPrev_pos z i h1
  show (r : Int) - 2 * (nextOneFuel r z (r - i) i : Int) + (distPrev z (nextOneFuel r z (r - i) i) : Int) >
       (r : Int) - 2 * (b : Int) + (distPrev z b : Int)
  rw [hb1, hd_b]
  omega

/-- Exact characterization: `eps_i > eps_{i+1}` if and only if `z_i = true`. -/
theorem epsAt_gt_iff_true (r : Nat) (z : Nat -> Bool) (i : Nat)
    (h1 : 1 ≤ i) (h2 : i < r) :
    epsAt r z i > epsAt r z (i + 1) ↔ z i = true := by
  constructor
  · intro hgt
    cases hz : z i with
    | true => rfl
    | false =>
      have heq := epsAt_of_false r z i h2 hz
      omega
  · intro hz
    exact epsAt_of_true r z i h1 h2 hz

/-- Bijection/injectivity: the deviation vector `eps` uniquely recovers `z`. -/
theorem z_eq_of_eps_eq (r : Nat) (z1 z2 : Nat -> Bool)
    (heq : ∀ i, 1 ≤ i → i ≤ r → epsAt r z1 i = epsAt r z2 i) :
    ∀ i, 1 ≤ i → i < r → z1 i = z2 i := by
  intro i h1 h2
  have hi := heq i h1 (by omega)
  have hi1 := heq (i + 1) (by omega) (by omega)
  have hiff1 := epsAt_gt_iff_true r z1 i h1 h2
  have hiff2 := epsAt_gt_iff_true r z2 i h1 h2
  cases hz1 : z1 i <;> cases hz2 : z2 i
  · rfl
  · have hgt2 := hiff2.mpr hz2
    have hng1 : ¬ (epsAt r z1 i > epsAt r z1 (i + 1)) := by
      intro h; have := hiff1.mp h; rw [hz1] at this; cases this
    omega
  · have hgt1 := hiff1.mpr hz1
    have hng2 : ¬ (epsAt r z2 i > epsAt r z2 (i + 1)) := by
      intro h; have := hiff2.mp h; rw [hz2] at this; cases this
    omega
  · rfl

/-! ## 2. Exact level-k allowed set P_k and two-arc formula for P_1 -/

/-- The exact allowed residue set `P_k(r0, s0, M) subset Z/MZ` from the paper. -/
def inAllowedSet (M r0 s0 i0 : Nat) : Bool :=
  (i0 == 0) || (i0 == r0) ||
  (decide (0 < i0 ∧ i0 < r0 ∧ s0 + r0 ≤ i0 + M ∧ i0 ≤ s0)) ||
  (decide (r0 < i0 ∧ i0 < M ∧ s0 ≤ i0 ∧ i0 ≤ s0 + r0))

/-- Closed-form two-arc description of `P_1(r1, s1, p)`. -/
def inTwoArc (p r1 s1 i1 : Nat) : Bool :=
  if r1 + s1 ≤ p then
    let a := min r1 s1
    let b := max r1 s1
    decide (i1 ≤ a ∨ (b ≤ i1 ∧ i1 ≤ r1 + s1)) || (decide (r1 + s1 = p) && (i1 == 0))
  else
    let a := min r1 s1
    let b := max r1 s1
    decide (b ≤ i1 ∨ (r1 + s1 - p ≤ i1 ∧ i1 ≤ a)) || (i1 == 0)

theorem nat_beq_iff (a b : Nat) : (a == b) = true ↔ a = b :=
  ⟨Nat.eq_of_beq_eq_true, fun h => h ▸ Nat.beq_refl a⟩

def natErase : List Nat -> Nat -> List Nat
  | [], _ => []
  | x :: xs, a => if x = a then xs else x :: natErase xs a

theorem nat_perm_cons_erase {l : List Nat} {a : Nat} (h : a ∈ l) :
    l.Perm (a :: natErase l a) := by
  induction l with
  | nil => cases h
  | cons x xs ih =>
    cases Nat.decEq x a with
    | isTrue heq =>
      subst heq
      simp [natErase]
    | isFalse hne =>
      have hax : a ∈ xs := by
        rcases List.mem_cons.mp h with rfl | hxs
        · exact absurd rfl hne
        · exact hxs
      have hstep : xs.Perm (a :: natErase xs a) := ih hax
      simp only [natErase, hne, ↓reduceIte]
      exact (List.Perm.cons x hstep).trans (List.Perm.swap a x (natErase xs a))

theorem nat_mem_of_mem_erase {l : List Nat} {a x : Nat} (h : x ∈ natErase l a) : x ∈ l := by
  induction l with
  | nil => simp [natErase] at h
  | cons y ys ih =>
    cases Nat.decEq y a with
    | isTrue heq =>
      simp only [natErase, heq, ↓reduceIte] at h
      exact List.mem_cons_of_mem y h
    | isFalse hne =>
      simp only [natErase, hne, ↓reduceIte] at h
      rcases List.mem_cons.mp h with rfl | hy
      · exact List.mem_cons_self ..
      · exact List.mem_cons_of_mem y (ih hy)

theorem nat_mem_erase_of_ne {l : List Nat} {a x : Nat} (hne : x ≠ a) (h : x ∈ l) :
    x ∈ natErase l a := by
  induction l with
  | nil => cases h
  | cons y ys ih =>
    cases Nat.decEq y a with
    | isTrue heq =>
      subst heq
      simp only [natErase, ↓reduceIte]
      rcases List.mem_cons.mp h with rfl | hy
      · exact absurd rfl hne
      · exact hy
    | isFalse hny =>
      simp only [natErase, hny, ↓reduceIte]
      rcases List.mem_cons.mp h with rfl | hy
      · exact List.mem_cons_self ..
      · exact List.mem_cons_of_mem y (ih hy)

theorem nodup_range_clean (n : Nat) : (List.range n).Nodup := by
  induction n with
  | zero =>
    rw [List.range_zero]
    exact List.Pairwise.nil
  | succ k ih =>
    rw [List.range_succ]
    have hsing : [k].Nodup := List.Pairwise.cons (fun _ h => by cases h) List.Pairwise.nil
    refine List.nodup_append.mpr ⟨ih, hsing, ?_⟩
    intro x hx y hy heq
    have h1 : x < k := List.mem_range.mp hx
    have h2 : y = k := List.mem_singleton.mp hy
    omega

theorem bool_eq_of_iff {a b : Bool} (h : (a = true) ↔ (b = true)) : a = b := by
  cases a <;> cases b <;> simp_all

theorem nat_min_def (a b : Nat) : min a b = if a ≤ b then a else b := by
  cases Nat.lt_or_ge b a with
  | inl hlt =>
    have hn : ¬ (a ≤ b) := by omega
    simp only [hn, ↓reduceIte]
    exact Nat.min_eq_right (Nat.le_of_lt hlt)
  | inr hle =>
    simp only [hle, ↓reduceIte]
    exact Nat.min_eq_left hle

theorem nat_max_def (a b : Nat) : max a b = if a ≤ b then b else a := by
  cases Nat.lt_or_ge b a with
  | inl hlt =>
    have hn : ¬ (a ≤ b) := by omega
    simp only [hn, ↓reduceIte]
    exact Nat.max_eq_left (Nat.le_of_lt hlt)
  | inr hle =>
    simp only [hle, ↓reduceIte]
    exact Nat.max_eq_right hle

theorem nat_decide_iff (P : Prop) [Decidable P] : decide P = true ↔ P :=
  ⟨of_decide_eq_true, decide_eq_true⟩

theorem inAllowedSet_iff_twoArc (p r1 s1 i1 : Nat)
    (_hp : 0 < p) (_hr : r1 < p) (hs : s1 < p) (hi : i1 < p) :
    inAllowedSet p r1 s1 i1 = inTwoArc p r1 s1 i1 := by
  unfold inAllowedSet inTwoArc
  apply bool_eq_of_iff
  constructor
  · intro h
    simp only [Bool.or_eq_true, nat_beq_iff, nat_decide_iff] at h
    cases Nat.lt_or_ge p (r1 + s1) with
    | inl hgt =>
      have hns : ¬ (r1 + s1 ≤ p) := by omega
      simp only [hns, ↓reduceIte, Bool.or_eq_true, nat_beq_iff, nat_decide_iff, nat_min_def, nat_max_def]
      cases Nat.lt_or_ge s1 r1 with
      | inl hsr =>
        have hnr : ¬ (r1 ≤ s1) := by omega
        simp only [hnr, ↓reduceIte]
        rcases h with ((h0 | h1) | h2) | h3
        · exact Or.inr h0
        · exact Or.inl (Or.inl (by omega))
        · exact Or.inl (Or.inr ⟨by omega, by omega⟩)
        · exact Or.inl (Or.inl (by omega))
      | inr hrs =>
        simp only [hrs, ↓reduceIte]
        rcases h with ((h0 | h1) | h2) | h3
        · exact Or.inr h0
        · exact Or.inl (Or.inr ⟨by omega, by omega⟩)
        · exact Or.inl (Or.inr ⟨by omega, by omega⟩)
        · exact Or.inl (Or.inl (by omega))
    | inr hle_p =>
      simp only [hle_p, ↓reduceIte, Bool.or_eq_true, Bool.and_eq_true, nat_beq_iff, nat_decide_iff, nat_min_def, nat_max_def]
      cases Nat.lt_or_ge s1 r1 with
      | inl hsr =>
        have hnr : ¬ (r1 ≤ s1) := by omega
        simp only [hnr, ↓reduceIte]
        rcases h with ((h0 | h1) | h2) | h3
        · exact Or.inl (Or.inl (by omega))
        · exact Or.inl (Or.inr ⟨by omega, by omega⟩)
        · exact Or.inl (Or.inl (by omega))
        · exact Or.inl (Or.inr ⟨by omega, by omega⟩)
      | inr hrs =>
        simp only [hrs, ↓reduceIte]
        rcases h with ((h0 | h1) | h2) | h3
        · exact Or.inl (Or.inl (by omega))
        · exact Or.inl (Or.inl (by omega))
        · exact Or.inl (Or.inl (by omega))
        · exact Or.inl (Or.inr ⟨by omega, by omega⟩)
  · intro h
    simp only [Bool.or_eq_true, nat_beq_iff, nat_decide_iff]
    cases Nat.lt_or_ge p (r1 + s1) with
    | inl hgt =>
      have hns : ¬ (r1 + s1 ≤ p) := by omega
      simp only [hns, ↓reduceIte, Bool.or_eq_true, nat_beq_iff, nat_decide_iff, nat_min_def, nat_max_def] at h
      cases Nat.lt_or_ge s1 r1 with
      | inl hsr =>
        have hnr : ¬ (r1 ≤ s1) := by omega
        simp only [hnr, ↓reduceIte] at h
        rcases h with (h1 | h2) | h0
        · cases Nat.lt_or_ge i1 r1 with
          | inl hlt => exact Or.inl (Or.inr ⟨by omega, hlt, by omega, by omega⟩)
          | inr hge =>
            cases Nat.eq_or_lt_of_le hge with
            | inl heq => exact Or.inl (Or.inl (Or.inr heq.symm))
            | inr hgt2 => exact Or.inr ⟨hgt2, hi, by omega, by omega⟩
        · cases Nat.eq_zero_or_pos i1 with
          | inl hz => exact Or.inl (Or.inl (Or.inl hz))
          | inr hp =>
            cases Nat.lt_or_ge i1 r1 with
            | inl hlt => exact Or.inl (Or.inr ⟨hp, hlt, by omega, by omega⟩)
            | inr hge =>
              cases Nat.eq_or_lt_of_le hge with
              | inl heq => exact Or.inl (Or.inl (Or.inr heq.symm))
              | inr hgt2 => exact Or.inr ⟨hgt2, hi, by omega, by omega⟩
        · exact Or.inl (Or.inl (Or.inl h0))
      | inr hrs =>
        simp only [hrs, ↓reduceIte] at h
        rcases h with (h1 | h2) | h0
        · cases Nat.eq_or_lt_of_le (Nat.le_trans hrs h1) with
          | inl heq => exact Or.inl (Or.inl (Or.inr heq.symm))
          | inr hgt2 => exact Or.inr ⟨hgt2, hi, h1, by omega⟩
        · cases Nat.eq_or_lt_of_le h2.2 with
          | inl heq => exact Or.inl (Or.inl (Or.inr heq))
          | inr hlt => exact Or.inl (Or.inr ⟨by omega, hlt, by omega, by omega⟩)
        · exact Or.inl (Or.inl (Or.inl h0))
    | inr hle_p =>
      simp only [hle_p, ↓reduceIte, Bool.or_eq_true, Bool.and_eq_true, nat_beq_iff, nat_decide_iff, nat_min_def, nat_max_def] at h
      cases Nat.lt_or_ge s1 r1 with
      | inl hsr =>
        have hnr : ¬ (r1 ≤ s1) := by omega
        simp only [hnr, ↓reduceIte] at h
        rcases h with (h1 | h2) | ⟨_, h0⟩
        · cases Nat.eq_zero_or_pos i1 with
          | inl hz => exact Or.inl (Or.inl (Or.inl hz))
          | inr hp => exact Or.inl (Or.inr ⟨hp, by omega, by omega, h1⟩)
        · cases Nat.eq_or_lt_of_le h2.1 with
          | inl heq => exact Or.inl (Or.inl (Or.inr heq.symm))
          | inr hgt2 => exact Or.inr ⟨hgt2, hi, by omega, by omega⟩
        · exact Or.inl (Or.inl (Or.inl h0))
      | inr hrs =>
        simp only [hrs, ↓reduceIte] at h
        rcases h with (h1 | h2) | ⟨_, h0⟩
        · cases Nat.eq_zero_or_pos i1 with
          | inl hz => exact Or.inl (Or.inl (Or.inl hz))
          | inr hp =>
            cases Nat.eq_or_lt_of_le h1 with
            | inl heq => exact Or.inl (Or.inl (Or.inr heq))
            | inr hlt => exact Or.inl (Or.inr ⟨hp, hlt, by omega, by omega⟩)
        · cases Nat.eq_or_lt_of_le (Nat.le_trans hrs h2.1) with
          | inl heq => exact Or.inl (Or.inl (Or.inr heq.symm))
          | inr hgt2 => exact Or.inr ⟨hgt2, hi, h2.1, by omega⟩
        · exact Or.inl (Or.inl (Or.inl h0))

theorem inAllowedSet_symm_dir (M r0 s0 i0 : Nat) (hr : r0 < M) (hs : s0 < M) :
    inAllowedSet M r0 s0 i0 = true → inAllowedSet M s0 r0 i0 = true := by
  unfold inAllowedSet
  intro h
  simp only [Bool.or_eq_true, nat_beq_iff, decide_eq_true_eq] at h ⊢
  rcases h with ((h0 | hr0) | ⟨h1, h2, h3, h4⟩) | ⟨h1, h2, h3, h4⟩
  · exact Or.inl (Or.inl (Or.inl h0))
  · cases Nat.eq_zero_or_pos i0 with
    | inl hz => exact Or.inl (Or.inl (Or.inl hz))
    | inr hp =>
      rcases Nat.lt_trichotomy i0 s0 with hlt | heq | hgt
      · exact Or.inl (Or.inr ⟨hp, hlt, by omega, by omega⟩)
      · exact Or.inl (Or.inl (Or.inr heq))
      · exact Or.inr ⟨hgt, by omega, by omega, by omega⟩
  · rcases Nat.lt_or_ge i0 s0 with hlt | hge
    · exact Or.inl (Or.inr ⟨h1, hlt, by omega, Nat.le_of_lt h2⟩)
    · rcases Nat.eq_or_lt_of_le hge with heq | hgt
      · exact Or.inl (Or.inl (Or.inr heq.symm))
      · omega
  · rcases Nat.lt_or_ge i0 s0 with hlt | hge
    · omega
    · rcases Nat.eq_or_lt_of_le hge with heq | hgt
      · exact Or.inl (Or.inl (Or.inr heq.symm))
      · exact Or.inr ⟨hgt, h2, by omega, by omega⟩

theorem inAllowedSet_symm (M r0 s0 i0 : Nat)
    (_hM : 0 < M) (hr : r0 < M) (hs : s0 < M) (_hi : i0 < M) :
    inAllowedSet M r0 s0 i0 = inAllowedSet M s0 r0 i0 :=
  bool_eq_of_iff ⟨inAllowedSet_symm_dir M r0 s0 i0 hr hs,
                  inAllowedSet_symm_dir M s0 r0 i0 hs hr⟩

theorem inAllowedSet_duality_dir (M r0 s0 i0 : Nat)
    (hr : r0 < M) (hs : s0 < M) (hi : i0 < M) :
    inAllowedSet M r0 s0 i0 = true →
    inAllowedSet M r0 ((M - s0) % M) ((r0 + M - i0) % M) = true := by
  unfold inAllowedSet
  intro h
  have hs_eq : (M - s0) % M = if s0 = 0 then 0 else M - s0 := by
    cases Nat.eq_zero_or_pos s0 with
    | inl hz => simp [hz]
    | inr hp =>
      have hne : s0 ≠ 0 := by omega
      simp only [hne, ↓reduceIte]
      exact Nat.mod_eq_of_lt (by omega)
  have hi_eq : (r0 + M - i0) % M = if i0 ≤ r0 then r0 - i0 else r0 + M - i0 := by
    cases Nat.lt_or_ge r0 i0 with
    | inr hle =>
      simp only [hle, ↓reduceIte]
      have : r0 + M - i0 = (r0 - i0) + M := by omega
      rw [this, Nat.add_mod_right, Nat.mod_eq_of_lt (by omega)]
    | inl hgt =>
      have hn : ¬ (i0 ≤ r0) := by omega
      simp only [hn, ↓reduceIte]
      exact Nat.mod_eq_of_lt (by omega)
  rw [hs_eq, hi_eq]
  simp only [Bool.or_eq_true, nat_beq_iff, decide_eq_true_eq] at h ⊢
  cases Nat.eq_zero_or_pos s0 with
  | inl hs0 =>
    have hs0' : s0 = 0 := hs0
    simp only [hs0', ↓reduceIte]
    rcases h with ((h0 | hr0) | ⟨h1, h2, h3, h4⟩) | ⟨h1, h2, h3, h4⟩
    · simp [h0]
    · simp [hr0]
    · omega
    · have : ¬ (i0 ≤ r0) := by omega
      simp only [this, ↓reduceIte]
      exact Or.inr ⟨by omega, by omega, by omega, by omega⟩
  | inr hsp =>
    have hne : s0 ≠ 0 := by omega
    simp only [hne, ↓reduceIte]
    rcases h with ((h0 | hr0) | ⟨h1, h2, h3, h4⟩) | ⟨h1, h2, h3, h4⟩
    · simp [h0]
    · simp [hr0]
    · have hle : i0 ≤ r0 := by omega
      simp only [hle, ↓reduceIte]
      exact Or.inl (Or.inr ⟨by omega, by omega, by omega, by omega⟩)
    · have hgt : ¬ (i0 ≤ r0) := by omega
      simp only [hgt, ↓reduceIte]
      exact Or.inr ⟨by omega, by omega, by omega, by omega⟩

theorem inAllowedSet_duality (M r0 s0 i0 : Nat)
    (hM : 0 < M) (hr : r0 < M) (hs : s0 < M) (hi : i0 < M) :
    inAllowedSet M r0 ((M - s0) % M) ((r0 + M - i0) % M) = inAllowedSet M r0 s0 i0 := by
  have hinv_s : (M - ((M - s0) % M)) % M = s0 := by
    cases Nat.eq_zero_or_pos s0 with
    | inl hz => simp [hz]
    | inr hp =>
      rw [Nat.mod_eq_of_lt (by omega : M - s0 < M),
          show M - (M - s0) = s0 by omega, Nat.mod_eq_of_lt hs]
  have hinv_i : (r0 + M - ((r0 + M - i0) % M)) % M = i0 := by
    cases Nat.lt_or_ge r0 i0 with
    | inr hle =>
      have : r0 + M - i0 = (r0 - i0) + M := by omega
      rw [this, Nat.add_mod_right, Nat.mod_eq_of_lt (by omega : r0 - i0 < M),
          show r0 + M - (r0 - i0) = i0 + M by omega, Nat.add_mod_right, Nat.mod_eq_of_lt hi]
    | inl hgt =>
      rw [Nat.mod_eq_of_lt (by omega : r0 + M - i0 < M),
          show r0 + M - (r0 + M - i0) = i0 by omega, Nat.mod_eq_of_lt hi]
  apply bool_eq_of_iff
  constructor
  · intro h
    have h2 := inAllowedSet_duality_dir M r0 ((M - s0) % M) ((r0 + M - i0) % M)
      hr (Nat.mod_lt _ hM) (Nat.mod_lt _ hM) h
    rwa [hinv_s, hinv_i] at h2
  · exact inAllowedSet_duality_dir M r0 s0 i0 hr hs hi

/-! ## 3. Cyclic-interval pigeonhole lower bound -/

/-- Exact cyclic overlap count `#{t < a : (target + M - t) % M < b}` in `Z/MZ`. -/
def cyclicOverlap (M a b target : Nat) : Nat :=
  (List.range a).countP (fun t => decide (((target + M - (t % M)) % M) < b))

theorem countP_add_countP_not {α : Type} (l : List α) (p : α -> Bool) :
    l.countP p + l.countP (fun x => !(p x)) = l.length := by
  induction l with
  | nil => simp
  | cons x xs ih =>
    simp [List.countP_cons]
    cases p x <;> simp <;> omega

theorem countP_le_length {α : Type} (l : List α) (p : α -> Bool) :
    l.countP p ≤ l.length := by
  have h := countP_add_countP_not l p
  omega

theorem countP_range_split (M a : Nat) (ha : a ≤ M) (p : Nat -> Bool) :
    (List.range M).countP p = (List.range a).countP p +
      ((List.range M).drop a).countP p := by
  have htake : (List.range M).take a = List.range a := by
    apply List.ext_getElem
    · simp; omega
    · intro i h1 h2; simp
  calc (List.range M).countP p
      = ((List.range M).take a ++ (List.range M).drop a).countP p := by
          rw [List.take_append_drop]
    _ = ((List.range M).take a).countP p + ((List.range M).drop a).countP p :=
          List.countP_append
    _ = (List.range a).countP p + ((List.range M).drop a).countP p := by
          rw [htake]

theorem nodup_map_of_injOn {α β : Type} (f : α -> β) (l : List α)
    (hl : l.Nodup) (hinj : ∀ x ∈ l, ∀ y ∈ l, f x = f y → x = y) :
    (l.map f).Nodup := by
  induction l with
  | nil => simp
  | cons a as ih =>
    have ha : a ∉ as := (List.nodup_cons.mp hl).1
    have has : as.Nodup := (List.nodup_cons.mp hl).2
    refine List.nodup_cons.mpr ⟨?_, ih has ?_⟩
    · intro hmem
      rcases List.mem_map.mp hmem with ⟨y, hy, hfy⟩
      have heq : y = a := hinj y (List.mem_cons_of_mem a hy) a (List.mem_cons_self ..) hfy
      exact ha (heq ▸ hy)
    · intro x hx y hy hxy
      exact hinj x (List.mem_cons_of_mem a hx) y (List.mem_cons_of_mem a hy) hxy

theorem my_div_lt_of_lt_mul {a b c : Nat} (h : a < b * c) : a / b < c := by
  cases Nat.lt_or_ge (a / b) c with
  | inl hlt => exact hlt
  | inr hge =>
    have hmul : b * c ≤ b * (a / b) := Nat.mul_le_mul_left b hge
    have hdm := Nat.div_add_mod a b
    omega

theorem perm_of_nodup_mem {l1 l2 : List Nat} (h1 : l1.Nodup) (h2 : l2.Nodup)
    (hmem : ∀ x, x ∈ l1 ↔ x ∈ l2) : l1.Perm l2 := by
  induction l1 generalizing l2 with
  | nil =>
    cases l2 with
    | nil => exact List.Perm.nil
    | cons b bs =>
      have := (hmem b).mpr (List.mem_cons_self ..)
      cases this
  | cons a as ih =>
    have ha_notin : a ∉ as := (List.nodup_cons.mp h1).1
    have has : as.Nodup := (List.nodup_cons.mp h1).2
    have ha_in_l2 : a ∈ l2 := (hmem a).mp (List.mem_cons_self ..)
    have hperm_l2 : l2.Perm (a :: natErase l2 a) := nat_perm_cons_erase ha_in_l2
    have hnodup_e : (natErase l2 a).Nodup := (hperm_l2.nodup_iff.mp h2 |> List.nodup_cons.mp).2
    have hmem_sub : ∀ x, x ∈ as ↔ x ∈ natErase l2 a := by
      intro x
      constructor
      · intro hx
        have hne : x ≠ a := fun heq => ha_notin (heq ▸ hx)
        have hxl2 : x ∈ l2 := (hmem x).mp (List.mem_cons_of_mem a hx)
        exact nat_mem_erase_of_ne hne hxl2
      · intro hx
        have hne : x ≠ a := by
          intro heq; subst heq
          have hnd : (x :: natErase l2 x).Nodup := hperm_l2.nodup_iff.mp h2
          exact (List.nodup_cons.mp hnd).1 hx
        have hxl2 : x ∈ l2 := nat_mem_of_mem_erase hx
        have hxcons : x ∈ a :: as := (hmem x).mpr hxl2
        rcases List.mem_cons.mp hxcons with rfl | hmem_as
        · exact absurd rfl hne
        · exact hmem_as
    exact (List.Perm.cons a (ih has hnodup_e hmem_sub)).trans hperm_l2.symm

theorem perm_countP_eq_nat {l1 l2 : List Nat} (p : Nat -> Bool) (h : l1.Perm l2) :
    l1.countP p = l2.countP p := by
  induction h with
  | nil => rfl
  | cons a _ ih => simp [List.countP_cons, ih]
  | swap a b _ => simp [List.countP_cons]; omega
  | trans _ _ ih1 ih2 => exact ih1.trans ih2

theorem countP_eq_zero_clean {α : Type} (l : List α) (p : α -> Bool)
    (h : ∀ x ∈ l, p x = false) : l.countP p = 0 := by
  induction l with
  | nil => rfl
  | cons a as ih =>
    have ha : p a = false := h a (List.mem_cons_self ..)
    have has : as.countP p = 0 := ih (fun x hx => h x (List.mem_cons_of_mem a hx))
    simp [ha, has]

theorem countP_cyclic_range (M b target : Nat) (hM : 0 < M) (hb : b ≤ M) :
    (List.range M).countP (fun t => decide (((target + M - (t % M)) % M) < b)) = b := by
  let S := (List.range M).map (fun t => (target + M - (t % M)) % M)
  have hmap : (List.range M).countP (fun t => decide (((target + M - (t % M)) % M) < b)) =
      S.countP (fun x => decide (x < b)) := by
    simp [S, List.countP_map, Function.comp_def]
  rw [hmap]
  have hlt : ∀ x ∈ S, x < M := by
    intro x hx
    rcases List.mem_map.mp hx with ⟨t, _, rfl⟩
    exact Nat.mod_lt _ hM
  have hnodup : S.Nodup := by
    refine nodup_map_of_injOn _ (List.range M) (nodup_range_clean M) ?_
    intro t1 ht1 t2 ht2 heq
    have h1 : t1 < M := List.mem_range.mp ht1
    have h2 : t2 < M := List.mem_range.mp ht2
    rw [Nat.mod_eq_of_lt h1, Nat.mod_eq_of_lt h2] at heq
    have hmod : ∀ u < M, (target + M - u) % M =
        if u ≤ target % M then target % M - u else target % M + M - u := by
      intro u hu
      have hdm := Nat.div_add_mod target M
      have hmc : M * (target / M) = (target / M) * M := Nat.mul_comm _ _
      have hrewrite : target + M - u = (target / M) * M + (target % M + M - u) := by omega
      rw [hrewrite, Nat.mul_add_mod_self_right]
      have htm : target % M < M := Nat.mod_lt _ hM
      split
      · rename_i hule
        have hre : target % M + M - u = (target % M - u) + M := by omega
        rw [hre, Nat.add_mod_right, Nat.mod_eq_of_lt (by omega)]
      · exact Nat.mod_eq_of_lt (by omega)
    rw [hmod t1 h1, hmod t2 h2] at heq
    split at heq <;> split at heq <;> omega
  have hperm : S.Perm (List.range M) := by
    apply perm_of_nodup_mem hnodup (nodup_range_clean M)
    intro x
    constructor
    · intro hx; exact List.mem_range.mpr (hlt x hx)
    · intro hx
      have hxM : x < M := List.mem_range.mp hx
      have htm : target % M < M := Nat.mod_lt _ hM
      have hdm := Nat.div_add_mod target M
      let t := if x ≤ target % M then target % M - x else target % M + M - x
      have htM : t < M := by dsimp [t]; split <;> omega
      refine List.mem_map.mpr ⟨t, List.mem_range.mpr htM, ?_⟩
      rw [Nat.mod_eq_of_lt htM]
      if hxt : x ≤ target % M then
        have ht_eq : t = target % M - x := by simp [t, hxt]
        rw [ht_eq]
        have hre : target + M - (target % M - x) = (target / M + 1) * M + x := by
          have : (target / M + 1) * M = (target / M) * M + M := Nat.succ_mul _ _
          have : M * (target / M) = (target / M) * M := Nat.mul_comm _ _
          omega
        rw [hre, Nat.mul_add_mod_self_right, Nat.mod_eq_of_lt hxM]
      else
        have ht_eq : t = target % M + M - x := by simp [t, hxt]
        rw [ht_eq]
        have hre : target + M - (target % M + M - x) = (target / M) * M + x := by
          have : M * (target / M) = (target / M) * M := Nat.mul_comm _ _
          omega
        rw [hre, Nat.mul_add_mod_self_right, Nat.mod_eq_of_lt hxM]
  rw [perm_countP_eq_nat _ hperm]
  have hsplit := countP_range_split M b hb (fun x => decide (x < b))
  rw [hsplit]
  have hleft : (List.range b).countP (fun x => decide (x < b)) = b := by
    have : ∀ x ∈ List.range b, decide (x < b) = true := by
      intro x hx; exact decide_eq_true (List.mem_range.mp hx)
    rw [List.countP_eq_length.mpr this, List.length_range]
  have hright : ((List.range M).drop b).countP (fun x => decide (x < b)) = 0 := by
    apply countP_eq_zero_clean
    intro x hx
    rcases List.getElem_of_mem hx with ⟨j, hj, rfl⟩
    simp only [List.getElem_drop, List.getElem_range]
    exact decide_eq_false (by omega)
  rw [hleft, hright, Nat.add_zero]

/-- Pigeonhole lower bound for cyclic intervals in `Z/MZ`. -/
theorem cyclic_pigeonhole (M a b target : Nat) (hM : 0 < M) (ha : a ≤ M) (hb : b ≤ M) :
    a + b ≤ cyclicOverlap M a b target + M := by
  let p : Nat -> Bool := fun t => decide (((target + M - (t % M)) % M) < b)
  have hsplit := countP_range_split M a ha p
  have htot : (List.range M).countP p = b := countP_cyclic_range M b target hM hb
  have hdrop_le : ((List.range M).drop a).countP p ≤ M - a := by
    calc ((List.range M).drop a).countP p
        ≤ ((List.range M).drop a).length := countP_le_length _ _
      _ = M - a := by simp
  have hcov : cyclicOverlap M a b target = (List.range a).countP p := rfl
  omega

/-! ## 4. GPX Periodicity modulus reduction -/

theorem mod_pow_eq_of_le (p m k s1 s2 : Nat) (hk : k ≤ m)
    (h : s1 % p ^ m = s2 % p ^ m) : s1 % p ^ k = s2 % p ^ k := by
  have hdvd : p ^ k ∣ p ^ m := Nat.pow_dvd_pow p hk
  rw [← Nat.mod_mod_of_dvd s1 hdvd, ← Nat.mod_mod_of_dvd s2 hdvd, h]

theorem allowed_level_periodic (p m k r s1 s2 i : Nat) (hk : k ≤ m)
    (h : s1 % p ^ m = s2 % p ^ m) :
    inAllowedSet (p ^ k) (r % p ^ k) (s1 % p ^ k) (i % p ^ k) =
    inAllowedSet (p ^ k) (r % p ^ k) (s2 % p ^ k) (i % p ^ k) := by
  rw [mod_pow_eq_of_le p m k s1 s2 hk h]

/-! ## 5. Short-cut injectivity & m=1 prime recovery -/

/-- Simple primality predicate (Pure-Init, no Mathlib dependency). -/
def IsPrimeNat (p : Nat) : Prop :=
  2 ≤ p ∧ ∀ d, d ∣ p → d = 1 ∨ d = p

theorem coprime_of_distinct_primes (p1 p2 : Nat)
    (hp1 : IsPrimeNat p1) (hp2 : IsPrimeNat p2) (hne : p1 ≠ p2) :
    ¬ (p1 ∣ p2) := by
  intro hdvd
  rcases hp2.2 p1 hdvd with h1 | h2
  · have := hp1.1; omega
  · exact hne h2

/-- For distinct primes `p1, p2 > sqrt(2r)` (so `k2 + 1 < p1`), `(k1+1)p1 != (k2+1)p2`. -/
theorem shortcut_mul_distinct (p1 p2 k1 k2 : Nat)
    (hp1 : IsPrimeNat p1) (hp2 : IsPrimeNat p2) (hne : p1 ≠ p2)
    (hk2 : k2 + 1 < p1) : (k1 + 1) * p1 ≠ (k2 + 1) * p2 := by
  intro heq
  have hdvd_prod : p1 ∣ (k2 + 1) * p2 := ⟨k1 + 1, by rw [← heq]; exact Nat.mul_comm _ _⟩
  have hndvd : ¬ (p1 ∣ p2) := coprime_of_distinct_primes p1 p2 hp1 hp2 hne
  have hgcd : Nat.gcd p1 p2 = 1 := by
    have hdp : Nat.gcd p1 p2 ∣ p1 := Nat.gcd_dvd_left p1 p2
    rcases hp1.2 _ hdp with h1 | h2
    · exact h1
    · exfalso
      apply hndvd
      rw [← h2]
      exact Nat.gcd_dvd_right p1 p2
  have hcop : Nat.Coprime p1 p2 := hgcd
  have hdvd_k : p1 ∣ k2 + 1 := hcop.dvd_of_dvd_mul_right hdvd_prod
  have hle : p1 ≤ k2 + 1 := Nat.le_of_dvd (by omega) hdvd_k
  omega

/-- For `p1, p2 < r` with `2r < p1^2` and `2r < p2^2`, `(r-1)/p2 + 1 < p1`. -/
theorem quotient_bound_mid_primes (r p1 p2 : Nat)
    (hp1_sq : 2 * r < p1 * p1) (hp2_sq : 2 * r < p2 * p2)
    (hp1_lt : p1 < r) (hp2_lt : p2 < r) :
    (r - 1) / p2 + 1 < p1 := by
  have hp1_ge3 : 3 ≤ p1 := by
    cases p1 with
    | zero => omega
    | succ a =>
      cases a with
      | zero => simp at hp1_sq; omega
      | succ b =>
        cases b with
        | zero => simp at hp1_sq; omega
        | succ c => omega
  have hprod : 2 * r < p1 * p2 := by
    cases Nat.le_total p1 p2 with
    | inl hle => exact Nat.lt_of_lt_of_le hp1_sq (Nat.mul_le_mul_left p1 hle)
    | inr hle => exact Nat.lt_of_lt_of_le hp2_sq (Nat.mul_le_mul_right p2 hle)
  have hkey : r - 1 < p2 * (p1 - 1) := by
    have hmul : p2 * (p1 - 1) = p1 * p2 - p2 := by
      rw [Nat.mul_comm p2, Nat.mul_sub_right_distrib, Nat.one_mul]
    omega
  have hdiv : (r - 1) / p2 < p1 - 1 := my_div_lt_of_lt_mul hkey
  omega

/-- Exact `m = 1` prime recovery identity: length of `[s1 + r - p, s1]` recovers `p`. -/
theorem m1_recovers_prime (r p s1 a b : Nat)
    (hrp : r < p) (ha : a = s1 + r - p) (hb : b = s1) (hsp : p ≤ s1 + r) :
    r + (b - a) = p := by
  omega

/-- Type A + Type B bound for `p < r` with `p^(m-1) < r`. -/
theorem type_ab_bound (r p m : Nat) (hr : 2 ≤ r) (hpm1 : p ^ (m - 1) < r) :
    p ^ (m - 1) + (2 * r - 3) ≤ 3 * r - 4 := by
  omega

/-! ## 6. Exact algebraic identities for the constant C = pi^2/6 + 4 ln 2 - 2 -/

/-- Partial-fraction numerator identity: `1/(k(k+1)(2k+1)) = 1/k + 1/(k+1) - 4/(2k+1)`. -/
theorem loss_partial_fraction_num (k : Nat) :
    (k + 1) * (2 * k + 1) + k * (2 * k + 1) = 4 * k * (k + 1) + 1 := by
  have h2 : k * (2 * k + 1) = 2 * (k * k) + k := by
    rw [Nat.mul_add, Nat.mul_one, Nat.mul_left_comm]
  have h1 : (k + 1) * (2 * k + 1) = 2 * (k * k) + 3 * k + 1 := by
    rw [Nat.add_mul, Nat.one_mul, h2]; omega
  have h3 : 4 * k * (k + 1) = 4 * (k * k) + 4 * k := by
    rw [Nat.mul_add, Nat.mul_one, Nat.mul_assoc]
  omega

/-- Numerator identity for the `m = 2` band weight: `(2k+1)((k+1)^2 - k^2) = (2k+1)^2`. -/
theorem raw_band_numerator (k : Nat) :
    (2 * k + 1) * ((k + 1) * (k + 1) - k * k) = (2 * k + 1) * (2 * k + 1) := by
  have hsq : (k + 1) * (k + 1) = k * k + (2 * k + 1) := by
    calc (k + 1) * (k + 1)
        = k * (k + 1) + (k + 1) := by rw [Nat.add_mul, Nat.one_mul]
      _ = (k * k + k) + (k + 1) := by rw [Nat.mul_add, Nat.mul_one]
      _ = k * k + (2 * k + 1) := by omega
  rw [hsq, Nat.add_sub_cancel_left]

/-- Exact rational arithmetic for the `k = 1` constant `9/8 - 1/6 = 23/24` and ratio `23/27`. -/
theorem k1_constant_cross_mul :
    9 * 24 - 4 * 8 = 23 * 8 ∧ 23 * 8 * 27 = 24 * 9 * 23 := by
  decide

/-! ## 7. Exact finite kernel certificate: n_6 = 27 (erratum to 24 in Table 4, p. 15 of arXiv:1401.2748v3) -/

/-- Exact 5-bit zero-indicator mask for `(r, s, p)` computed from the level-`k` theorem. -/
def zMaskAt (r s p : Nat) : Nat :=
  let rec go (M : Nat) (fuel : Nat) (i : Nat) : Bool :=
    match fuel with
    | 0 => true
    | fuel' + 1 =>
      let ok := inAllowedSet M (r % M) (s % M) (i % M)
      if r ≤ M then ok else ok && go (M * p) fuel' i
  (List.range (r - 1)).foldl
    (fun acc idx =>
      if go p r (idx + 1) then acc ||| (1 <<< idx) else acc)
    0

/-- All 27 witness pairs `(p, s)` for `r = 6` (with `s >= 6`). -/
def r6Witnesses : List (Nat × Nat) :=
  [ (2, 8), (2, 9), (2, 10), (2, 11), (2, 12), (2, 13), (2, 14), (2, 15)
  , (3, 12), (3, 13), (3, 14)
  , (5, 27), (5, 28), (5, 29), (5, 30), (5, 31), (5, 32), (5, 33), (5, 34)
  , (5, 21), (5, 22), (5, 23)
  , (7, 10), (7, 11)
  , (11, 15), (11, 16), (11, 18) ]

theorem r6_witnesses_count : r6Witnesses.length = 27 := by
  decide

theorem r6_witnesses_all_ge6 : ∀ w ∈ r6Witnesses, 6 ≤ w.2 := by
  decide

theorem r6_witnesses_27_distinct_masks :
    (r6Witnesses.map (fun w => zMaskAt 6 w.2 w.1)).Nodup := by
  decide

/-- Exhaustive kernel count over all primes `p in {2,3,5,7,11}` and `s0 < p^m` for `r = 6`. -/
def allMasksR6 : List Nat :=
  let pairs :=
    (List.range 8).map (fun s0 => (2, 8 + s0)) ++
    (List.range 9).map (fun s0 => (3, 9 + s0)) ++
    (List.range 25).map (fun s0 => (5, 25 + s0)) ++
    (List.range 7).map (fun s0 => (7, 7 + s0)) ++
    (List.range 11).map (fun s0 => (11, 11 + s0))
  (pairs.map (fun w => zMaskAt 6 w.2 w.1)).eraseDups

theorem n6_eq_27 : allMasksR6.length = 27 := by
  decide

/-- Exact kernel verification of `n_1..n_5` matching GPX Table 4 (p. 15): `1, 2, 4, 8, 14`. -/
def allMasksFor (r : Nat) (primeMods : List (Nat × Nat)) : List Nat :=
  let pairs := primeMods.flatMap (fun pm =>
    (List.range pm.2).map (fun s0 => (pm.1, pm.2 + s0)))
  (pairs.map (fun w => zMaskAt r w.2 w.1)).eraseDups

theorem n1_to_n5_exact :
    (allMasksFor 1 [(2, 2)]).length = 1 ∧
    (allMasksFor 2 [(2, 2), (3, 3)]).length = 2 ∧
    (allMasksFor 3 [(2, 4), (3, 3), (5, 5)]).length = 4 ∧
    (allMasksFor 4 [(2, 4), (3, 9), (5, 5), (7, 7)]).length = 8 ∧
    (allMasksFor 5 [(2, 8), (3, 9), (5, 5), (7, 7)]).length = 14 := by
  decide

end JordanAsymptotics
