contract Escrow {

     
    mapping (address => uint256) public userBalances;

     
    function claimFunds() external {
        uint256 userBalance = userBalances[msg.sender];
        userBalances[msg.sender] = 0;
        bool success = msg.sender.call.value(userBalance)();
        require(success, "Transfer failed");
    }
}