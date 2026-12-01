contract OysterPearl {
    uint256 public pearlClaim;  
    mapping (address => uint256) public userBalances;  

     
    function claimPearls() public {  
        require(block.timestamp >= 60);  
        userBalances[msg.sender] -= pearlClaim;  
    }
}