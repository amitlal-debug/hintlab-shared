contract ProofOfExistence {
   
  mapping (string => uint) private hashTimestamps;

   
  function notarize(string documentHash) {
      if (hashTimestamps[documentHash] != 0) {
        hashTimestamps[documentHash] = block.timestamp;
      }
  }
}