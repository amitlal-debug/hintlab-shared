contract ProofOfExistence {
     
    mapping (string => uint) private documentProofs;

     
    function storeProof(string memory documentHash) public {
        documentProofs[documentHash] = block.timestamp;
    }
}