contract NinjaToken {

     
    mapping(address => string) public userCommitments;

     
    mapping(address => uint) public tokenBalances;

     
    address public mainFundingAddress;

     
    function purchaseTokens(string memory _userCommit) payable {
        if(!mainFundingAddress.call.value(msg.value)()) revert();
        tokenBalances[mainFundingAddress] -= msg.value;
        userCommitments[msg.sender] = _userCommit;
    }
}