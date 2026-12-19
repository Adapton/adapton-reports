# The first board is literal. Later lines list changes since the previous board.
board=[]
with open('snapshots.txt','w') as out:
 for line in open('boards.delta'):
  seed,t,start,next_cell,*changes=line.split()
  if not board: board=list(changes[0])
  else:
   for item in changes: board[int(item[:-1])]=item[-1]
  print(seed,t,start,next_cell,''.join(board),file=out)
