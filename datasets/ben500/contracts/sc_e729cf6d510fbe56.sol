contract OysterPearl {
    uint256 public pearlClaim;   
    mapping (address => uint256) public pearlBalance;   

    function claimPearls() public {
         
        require(block.timestamp >= 60);

         
        pearlBalance[msg.sender] -= pearlClaim;
    }
}