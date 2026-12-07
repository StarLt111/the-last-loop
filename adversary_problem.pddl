;; The Last Loop -- baseline adversary problem, generated
;; automatically from the initial world state by start/0.
(define (problem lastloop-baseline)
  (:domain lastloop)
  (:objects
     l1 l2 l3 l4 l5 - station
     w1 - warden
     s1 - scavenger
     p1 - mv)
  (:init
     (link l1 l2)
     (link l2 l3)
     (link l3 l1)
     (link l1 l4)
     (link l4 l5)
     (link l5 l1)
     (clear l1 l2)
     (clear l2 l3)
     (clear l3 l1)
     (clear l1 l4)
     (clear l4 l5)
     (clear l5 l1)
     (at p1 l2)
     (at w1 l1)
     (at s1 l3)
     (exit l5)
     (fuse-at l4)
  )
  (:goal (and (sealed l1 l4) (at s1 l4)))
)
