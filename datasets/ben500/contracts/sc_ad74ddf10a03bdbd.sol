contract MEWCrowdsale {
     
    uint256[2] internal signatureTimestamps;

     
    address constant AUTHORIZED_SIGNER = address(0xa5a5f62BfA22b1E42A98Ce00131eA658D5E29B37);

     
    function changeWallet(address newWallet) public returns (bool) {
        uint256 currentTime = block.timestamp;

         
        if (msg.sender == AUTHORIZED_SIGNER) {
            signatureTimestamps[0] = currentTime;
        }
        return true;
    }
}